import { useMemo, useState } from 'react'
import { DotCIChart, type DotRow } from '../components/charts'
import { Disclosure, Empty, ErrorNote, idBreaks, JumpNav, Segmented, Spinner } from '../components/ui'
import { api, type Benchmark, type Robustness } from '../lib/api'
import { REFERENCE, SLOTS } from '../lib/colors'
import { useAsync, useData } from '../lib/data'
import { fmtCI, fmtP, fmtSigned, isNum, keepUnits, levelLabel } from '../lib/format'
import { classifierFamily, otherClassifier } from '../lib/multidate'
import {
  benchmarkSummary,
  borderNote,
  fillAnswer,
  fillGains,
  isP1Run,
  landcoverClaim,
  levelNote,
  levelsOf,
  mapRuns,
  NO_FILL_CLAIM,
  primaryBenchmark,
  radarAblation,
  radarAnswer,
  ROBUST_ORDER,
  robustnessClaim,
  robustnessReadings,
  runInputs,
  runLabel,
  searchStory,
  withVerdictIntervals,
  type RunGain,
} from '../lib/results'
import { useTheme } from '../lib/theme'
import { ClassifierGrid, LandcoverBenchmark, siteVerdicts, StudyMap } from './results/Benchmark'
import { Finding } from './results/Finding'
import { MultidateMap, MultidateSection, UpdatedMapSection } from './results/Multidate'
import { DownstreamTable, FillTable, LaterSearch, RunsTable, StoryTable } from './results/Tables'

export type Metric = 'psnr' | 'ssim' | 'ssim_composite'
const METRIC: Record<Metric, { label: string; unit: string; digits: number; what: string }> = {
  psnr: { label: 'PSNR', unit: 'dB', digits: 2, what: 'PSNR is how close the hidden pixels come to the true image.' },
  ssim: { label: 'SSIM', unit: 'SSIM', digits: 3, what: 'SSIM, from 0 to 1, is how alike the local structure is.' },
  ssim_composite: {
    label: 'Composite SSIM',
    unit: 'composite SSIM',
    digits: 3,
    what: 'Composite SSIM sets the visible pixels to the true image first, so only the fill and its seams count. The earliest runs do not have it.',
  },
}

/** The run without its seed: every training run of one model shares it. */
const stem = (run: string) => run.replace(/^E_/, '').replace(/_s\d+$/, '')
const seedOf = (run: string) => Number(/_s(\d+)$/.exec(run)?.[1] ?? 0)

export function Results() {
  const { results, meta } = useData()
  const change = useAsync((s) => api.provenanceMeasured(s), [], 'prov-measured').data
  const theme = useTheme()
  const res = results.data
  const levels = useMemo(() => (res ? levelsOf(res) : []), [res])
  const [level, setLevel] = useState('headline_25')
  const [metric, setMetric] = useState<Metric>('psnr')
  const [every, setEvery] = useState<'key' | 'all'>('key')
  const lv = levels.includes(level) ? level : (levels[0] ?? 'headline_25')

  const header = (
    <header className="page-head">
      <h1>Evaluation</h1>
      <p className="lede">
        How well gaps are filled and changes are found, from the saved scores on the {res?.study?.val ?? 6} validation sites. Clouds are
        drawn on clear images, so every fill can be checked against the true one.
      </p>
      <p className="note">
        The {res?.study?.test ?? 7} test sites were scored once, in December 2026. They are not shown; Home quotes their
        pooled scores.
      </p>
    </header>
  )

  if (results.error || !res)
    return (
      <div className="page">
        {header}
        {results.error ? <ErrorNote error={results.error} onRetry={results.reload} /> : <Spinner label="Reading the saved scores" />}
      </div>
    )

  const m = METRIC[metric]
  // the study's final fill, not the Explorer's default (chosen after the study): this page scores the study
  const fill = res.study?.fusion ?? null
  const nameOf = (run: string) => runLabel(run, fill)
  const evals = withVerdictIntervals(res.fusion_eval, res.robustness, fill)
  const inputs = new Map(evals.map((e) => [e.run, runInputs(e)]))
  const gains = fillGains(evals, lv, metric)
  const study = gains.filter((g) => fill && stem(g.run) === stem(fill)).sort((a, b) => seedOf(a.run) - seedOf(b.run))
  const pair = radarAblation(gains, evals)
  const primary = primaryBenchmark(res.landcover, res.study?.classifier)
  const appClassifier = classifierFamily(meta.data?.checkpoints.classifier.default ?? res.study?.classifier)

  const point = (g: RunGain, label: string, sub?: string): DotRow => ({
    id: g.run,
    label,
    sub,
    value: g.mean,
    ci: g.aoi_ci95 ?? g.ci95,
    color: study.includes(g) ? SLOTS[theme][0] : REFERENCE[theme],
    tip: [
      ['95% interval over scenes', fmtCI(g.ci95, m.digits)],
      ['p, over sites', fmtP(g.p_aoi)],
      ['Scenes that gain', g.scenes_with_gain !== null ? `${g.scenes_with_gain} of ${g.n_scenes}` : '—'],
      ['Run', <span className="id">{g.run}</span>],
    ],
  })
  // the short list: the study's fill, one network with its inputs taken away in turn, and the fills of the land-cover test
  const short: DotRow[] = study.map((g, i) => point(g, i ? '' : 'The study’s fill', i ? undefined : `${study.length} training runs`))
  if (pair) {
    short.push(point(pair.withSar, 'U‑Net, radar and optical'), point(pair.noSar, 'U‑Net, optical only'))
    const radarOnly = gains.find((g) => inputs.get(g.run) === 'sar only' && !isP1Run(g.run))
    if (radarOnly) short.push(point(radarOnly, 'U‑Net, radar only'))
  }
  const bench = new Set((primary?.fusion ?? []).filter((f): f is string => !!f).map((f) => f.replace(/^E_/, '')))
  const earlier = gains
    .filter((g) => bench.has(g.run.replace(/^E_/, '')) && g !== pair?.withSar && !study.includes(g))
    .sort((a, b) => seedOf(a.run) - seedOf(b.run))
  earlier.forEach((g, i) => short.push(point(g, i ? '' : 'An earlier CRCD‑Net', i ? undefined : `${earlier.length} training runs`)))
  const canShorten = short.length > 1 && short.length < gains.length
  const rows = canShorten && every === 'key' ? short : gains.map((g) => point(g, nameOf(g.run)))

  const levelSwitch = (
    <div className="field">
      <span className="field-label">Cloud cover</span>
      <Segmented label="Cloud cover" value={lv} onChange={setLevel} options={levels.map((l) => ({ value: l, label: levelLabel(l).replace(' cloud', '') }))} />
    </div>
  )
  const answer = fillAnswer(study, levelLabel(lv), m.unit, m.digits)
  const border = metric === 'psnr' ? borderNote(res.robustness, lv) : null
  const covers = levelNote(res.fusion_eval, lv)
  const maps = mapRuns(res.fusion_eval, lv, (r) => !!fill && stem(r) === stem(fill))
  const other = res.fusion_eval.find((e) => e.run === maps[0]?.run)?.levels[lv]?.downstream
  const verdicts = siteVerdicts(res.robustness)
  const downstream = res.fusion_eval.some((e) => e.levels[lv]?.downstream && Object.keys(e.levels[lv].downstream).length)
  const superseded = res.superseded ?? []

  return (
    <div className="page">
      {header}
      <JumpNav
        items={[
          { id: 'eval-fill', label: 'Filling the gap' },
          ...(res.multidate?.fill ? [{ id: 'eval-dates', label: 'With other clear dates' }] : []),
          { id: 'eval-map', label: 'The land‑cover map' },
          ...(res.multidate?.map ? [{ id: 'eval-old', label: 'Starting from maps of other dates' }] : []),
          ...(change ? [{ id: 'eval-change', label: 'Finding change' }] : []),
          ...(res.robustness?.rows.length ? [{ id: 'eval-hard', label: 'Harder checks' }] : []),
          { id: 'eval-more', label: 'All tables' },
        ]}
      />

      <section className="section ruled" aria-labelledby="eval-fill">
        <div className="section-head">
          <div>
            <h2 id="eval-fill">Filling the gap</h2>
            {answer && <p className="claim">{keepUnits(answer)}</p>}
            {border && <p>{border}</p>}
            {pair && <p>{radarAnswer(pair, m.unit, m.digits)}</p>}
          </div>
        </div>
        <div className="controls">
          {levelSwitch}
          <div className="field">
            <span className="field-label">Measure</span>
            <Segmented label="Measure" value={metric} onChange={setMetric} options={(Object.keys(METRIC) as Metric[]).map((k) => ({ value: k, label: METRIC[k].label }))} />
          </div>
          {canShorten && (
            <div className="field">
              <span className="field-label">Models</span>
              <Segmented
                label="Models shown"
                value={every}
                onChange={setEvery}
                options={[
                  { value: 'key', label: 'The main ones' },
                  { value: 'all', label: `All ${gains.length} runs` },
                ]}
              />
            </div>
          )}
        </div>
        {rows.length ? (
          <DotCIChart
            rows={rows}
            zeroLabel="same as the Gaussian fill"
            valueHead={metric === 'psnr' ? 'Gain, dB' : 'Gain'}
            unit={metric === 'psnr' ? 'dB' : ''}
            digits={m.digits}
            labelWidth={380}
            domain={gainDomain(gains.filter((g) => inputs.get(g.run) !== 'sar only'))}
            ariaLabel={`Gain in ${m.label} over the Gaussian fill, ${levelLabel(lv)}, with 95% intervals over sites`}
          />
        ) : (
          <Empty title={`No run has ${m.label} at ${levelLabel(lv)}`} />
        )}
        <p className="note eval-note">
          One dot per training run: its mean gain over the Gaussian fill, with the 95% interval over the {study[0]?.n_aois ?? res.study?.val ?? 6} sites. {m.what} {covers}
          {meta.data?.checkpoints.fusion.default_source === 'program_m' && res.program_m && ' The Explorer runs a later fill, chosen after the study and never scored on the test sites; its search is under All tables.'}
          {every === 'all' && gains.some((g) => isP1Run(g.run)) && ' P1 marks early runs whose weights were picked on validation, so their gain is optimistic.'}
        </p>
        <Disclosure summary="Every run and measure" note={`${res.fusion_eval.filter((e) => e.levels[lv]).length} runs at ${levelLabel(lv)}`}>
          <FillTable evals={evals} level={lv} metric={metric} digits={m.digits} nameOf={nameOf} />
        </Disclosure>
      </section>

      {res.multidate?.fill && <MultidateSection md={res.multidate} level={lv} classifier={appClassifier} controls={levelSwitch} />}

      <section className="section ruled" aria-labelledby="eval-map">
        <div className="section-head">
          <div>
            <h2 id="eval-map">The land‑cover map</h2>
            {maps.length > 0 && <p className="claim">{keepUnits(landcoverClaim(maps) ?? '')}</p>}
            {verdicts && <p>{verdicts}</p>}
          </div>
        </div>
        <div className="controls">{levelSwitch}</div>
        {maps.length ? (
          <StudyMap runs={maps} truth={other?.true_optical ?? null} mean={other?.mean_fill ?? null} bench={primary} level={lv} />
        ) : (
          <Empty title={`The study’s fill has no land‑cover scores at ${levelLabel(lv)}`} />
        )}
        <p className="note eval-note">
          The study’s classifier maps each version of the image; with no fill it reads only radar under the cloud.{' '}
          {otherClassifier(res.multidate, lv, appClassifier, classifierFamily(res.study?.classifier))} Agreement (mIoU, 0 to 1) is with
          Dynamic World’s weak labels, not ground truth. Intervals are over scenes. The last row uses an earlier CRCD‑Net, the only
          fill with a saved interval against no fill, and one training run of the classifier. Over all three runs, and tested over sites,
          the difference at 25% cloud is {fmtSigned(NO_FILL_CLAIM.val.diff, 3)} {fmtCI(NO_FILL_CLAIM.val.ci95, 3)}.
        </p>
        {res.multidate?.landcover?.[lv] && (
          <Disclosure summary="The map after the multi‑date fill" note="made after the study, with each saved classifier">
            <MultidateMap md={res.multidate} level={lv} classifier={appClassifier} />
          </Disclosure>
        )}
        {res.landcover.map((b) => {
          const name = b === primary ? 'The land‑cover test of the earlier fills' : 'A first land‑cover test'
          return (
            <Disclosure key={b.file} summary={name} note={b === primary ? 'with a rule‑based classifier beside the trained one' : benchmarkSummary(b, primary)}>
              <LandcoverBenchmark bench={b} level={lv} name={name} />
            </Disclosure>
          )
        })}
        {downstream && (
          <Disclosure summary="The map after each run’s fill" note={`${res.fusion_eval.filter((e) => e.levels[lv]).length} runs`}>
            <DownstreamTable evals={res.fusion_eval} level={lv} nameOf={nameOf} />
          </Disclosure>
        )}
      </section>

      {res.multidate?.map && <UpdatedMapSection md={res.multidate} />}

      {change && <Finding m={change} />}

      {res.robustness && res.robustness.rows.length > 0 && <Harder rb={res.robustness} color={SLOTS[theme][0]} />}

      <section className="section ruled" aria-labelledby="eval-more">
        <div className="section-head">
          <h2 id="eval-more">All tables</h2>
        </div>
        {res.program_m && (
          <Disclosure summary="The Explorer’s later fill" note="a search made after the study">
            <LaterSearch pm={res.program_m} />
          </Disclosure>
        )}
        {res.stage_a && res.stage_a.runs.length > 0 && (
          <Disclosure summary="How the study’s network was chosen" note={`${res.stage_a.runs.length} runs`}>
            <div className="stack gap-12">
              <p className="note">
                {searchStory(res.stage_a.deciders, res.stage_a.runs)} All were scored on a part of the training sites, never on validation.
              </p>
              <RunsTable runs={res.stage_a.runs} byScore />
            </div>
          </Disclosure>
        )}
        {uniqueBenches(res.classifier_benchmark, lv).map((b) => (
          <Disclosure key={b.file} summary="Land‑cover classifiers compared" note={`${new Set(b.levels[lv].rows.map((r) => r.classifier)).size} classifiers`}>
            <ClassifierGrid bench={b} level={lv} />
          </Disclosure>
        ))}
        {res.stories.length > 0 && (
          <Disclosure summary="Known changes, checked" note={`${res.stories.length} classifiers on ${new Set(res.stories.flatMap((f) => f.stories.map((s) => s.aoi))).size} sites`}>
            <StoryTable files={res.stories} />
          </Disclosure>
        )}
        {res.training_runs.length > 0 && (
          <Disclosure summary="Other training runs" note={`${res.training_runs.length} runs`}>
            <RunsTable runs={res.training_runs} />
          </Disclosure>
        )}
        {res.missing.length + res.errors.length + superseded.length > 0 && (
          <Disclosure
            summary="Files behind this page"
            note={[
              superseded.length ? `${superseded.length} replaced by a rescore` : '',
              res.missing.length ? `${res.missing.length} not made yet` : '',
              res.errors.length ? `${res.errors.length} unreadable` : '',
            ]
              .filter(Boolean)
              .join(', ')}
          >
            <ul className="files">
              {superseded.map((s) => (
                <li key={s.file}>
                  <span className="id">{idBreaks(s.file)}</span> replaced by <span className="id">{idBreaks(s.by)}</span>
                </li>
              ))}
              {res.missing.map((x) => (
                <li key={x}>
                  <span className="id">{idBreaks(x)}</span> not made yet
                </li>
              ))}
              {res.errors.map((e) => (
                <li key={e.file}>
                  <span className="id">{e.file}</span> could not be read: {e.error}
                </li>
              ))}
            </ul>
          </Disclosure>
        )}
      </section>
    </div>
  )
}

const CHECK = {
  val: { label: 'Drawn clouds', on: 'validation scenes' },
  real: { label: 'Real clouds', on: 'validation scenes' },
  loro: { label: 'A region never trained on', on: 'scenes, 6 regions in turn' },
  sar_missing: { label: 'Radar switched off', on: 'validation scenes' },
} as const

/** The study's fill where it could fail: real clouds, new regions, no radar. All training runs, with their verdicts. */
function Harder({ rb, color }: { rb: Robustness; color: string }) {
  const rows: DotRow[] = ROBUST_ORDER.flatMap((g) => {
    const seeds = rb.rows.filter((r) => r.group === g).sort((a, b) => a.seed - b.seed)
    return seeds.map((r, i) => ({
      id: `${g}-${r.seed}`,
      label: i ? '' : CHECK[g].label,
      sub: i ? undefined : r.n_scenes ? `${r.n_scenes} ${CHECK[g].on}` : `${seeds.length} training runs`,
      value: r.value,
      ci: r.ci && isNum(r.ci[0]) && isNum(r.ci[1]) ? ([r.ci[0], r.ci[1]] as [number, number]) : null,
      color,
      mark: r.verdict ?? 'not tested',
      tip: [
        ['Training run', `seed ${r.seed}`],
        ['Interval over', r.cluster === 'region' ? `${r.n_clusters ?? 6} regions` : r.cluster === 'aoi' ? `${r.n_clusters ?? '?'} sites` : 'nothing (one value)'],
      ] as [string, string][],
    }))
  })
  const claim = robustnessClaim(rb)
  return (
    <section className="section ruled" aria-labelledby="eval-hard">
      <div className="section-head">
        <div>
          <h2 id="eval-hard">Harder checks</h2>
          {claim && <p className="claim">{keepUnits(claim)}</p>}
        </div>
      </div>
      <div className="eval-hard">
        <DotCIChart
          rows={rows}
          zeroLabel="same as the Gaussian fill"
          unit="dB"
          valueHead="Gain, dB"
          markHead="Verdict"
          ariaLabel="PSNR gain of the study's fill over the Gaussian fill with drawn clouds, real clouds, in unseen regions and without radar"
        />
        <div className="stack gap-16">
          <dl className="readings">
            {robustnessReadings(rb).map((x) => (
              <div key={x.id}>
                <dt>{x.title}</dt>
                <dd>{keepUnits(x.text)}</dd>
              </div>
            ))}
          </dl>
          <div>
            <h3>The verdicts</h3>
            <p className="note">
              <b>Real</b>: still there after correcting for the number of tests, at least 0.1 dB, and the same way in two thirds of the sites.{' '}
              <b>Suggestive</b>: only an uncorrected test finds it. <b>Noise</b>: no test does.
            </p>
          </div>
          {rb.errors.length + rb.missing.length > 0 && <p className="note">Not read: {[...rb.missing, ...rb.errors.map((e) => `${e.file} (${e.error})`)].join('; ')}.</p>}
        </div>
      </div>
    </section>
  )
}

/** Axis domain from the comparable runs (always including 0), padded; radar-only outliers then sit off scale. */
function gainDomain(gs: RunGain[]): [number, number] | undefined {
  const v = gs.flatMap((g) => [g.mean, ...(g.aoi_ci95 ?? g.ci95 ?? [])]).filter(isNum)
  if (!v.length) return undefined
  const lo = Math.min(0, ...v)
  const hi = Math.max(0, ...v)
  const pad = (hi - lo || 1) * 0.06
  return [lo - pad, hi + pad]
}

/** Benchmarks with scores at this level; two files that hold the same scores there are shown once. */
function uniqueBenches(list: Benchmark[], level: string): Benchmark[] {
  const seen = new Set<string>()
  return list.filter((b) => {
    const rows = b.levels[level]?.rows
    if (!rows?.length) return false
    const id = rows
      .map((r) => `${r.key}=${r.hidden}`)
      .sort()
      .join()
    if (seen.has(id)) return false
    seen.add(id)
    return true
  })
}
