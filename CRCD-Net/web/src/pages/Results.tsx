import { useMemo, useState, type ReactNode } from 'react'
import { DotCIChart, type DotRow } from '../components/charts'
import { Caveat, Disclosure, Empty, ErrorNote, FigTitle, JumpNav, Segmented, Spinner, WithIds } from '../components/ui'
import type { Benchmark, FusionEval, MCell, ProgramM, TrainingRun } from '../lib/api'
import { defaultIsNotStudy, studyFill } from '../lib/checkpoints'
import { orderSeries, REFERENCE, seriesColors, SLOTS } from '../lib/colors'
import { useData } from '../lib/data'
import { fmtCI, fmtDate, fmtInt, fmtNum, fmtP, fmtPp, fmtSeconds, fmtSigned, isNum, LEVEL_LABELS, levelLabel, prettyAoi } from '../lib/format'
import {
  benchmarkSummary,
  classifierLabel,
  contrastLabel,
  contrastReading,
  fillName,
  fillGainOf,
  fillGains,
  finalFillSeeds,
  isP1Run,
  keyRuns,
  landcoverAnswer,
  levelsOf,
  loroSeedText,
  mCellText,
  pColumn,
  pipelineLabel,
  primaryBenchmark,
  programMLead,
  radarAblation,
  ROBUST_ORDER,
  ROBUST_SHORT,
  robustnessReadings,
  runInputs,
  runLabel,
  searchRunName,
  type RunGain,
} from '../lib/results'
import { useTheme } from '../lib/theme'

type Metric = 'psnr' | 'ssim' | 'ssim_composite'
const METRIC: Record<Metric, { label: string; unit: string; digits: number }> = {
  psnr: { label: 'PSNR (dB)', unit: 'dB', digits: 2 },
  ssim: { label: 'SSIM', unit: 'SSIM', digits: 3 },
  ssim_composite: { label: 'Composite SSIM', unit: 'comp. SSIM', digits: 3 },
}

export function Results() {
  const { results, meta } = useData()
  const theme = useTheme()
  const res = results.data
  const levels = useMemo(() => (res ? levelsOf(res) : []), [res])
  const [level, setLevel] = useState('headline_25')
  const [metric, setMetric] = useState<Metric>('psnr')
  const [runsShown, setRunsShown] = useState<'key' | 'all'>('key')
  const lv = levels.includes(level) ? level : (levels[0] ?? 'headline_25')

  // the header stays put while the logs load: the level choices show, disabled, so nothing below it jumps
  const levelOptions = res ? levels : Object.keys(LEVEL_LABELS)
  const header = (
    <header className="page-head">
      <div className="stack gap-4">
        <h1 className="page-title">Evaluation</h1>
        <p className="page-sub">Saved scores on the validation sites at each synthetic cloud level, every gain with its 95% interval.</p>
      </div>
      {levelOptions.length > 0 && (
        <Segmented
          label="Synthetic cloud level"
          value={lv}
          onChange={setLevel}
          options={levelOptions.map((l) => ({
            value: l,
            label: levelLabel(l),
            disabled: !res,
          }))}
        />
      )}
    </header>
  )
  const caveat = (
    <div className="res-caveat">
      <Caveat>
        <p>
          <b>Validation split only.</b> The {meta.data?.counts.test_withheld ?? ''} test sites were scored once (Phase 5, December 2026).
          No test site is shown here; Home quotes only their pooled scores from docs/claims.md.
        </p>
        <p>
          Clouds are synthetic except in the real‑cloud check of Fig. 3, which scores against a clear image of a nearby date. Land‑cover
          scores are agreement with Dynamic World weak labels, not ground truth.
        </p>
      </Caveat>
    </div>
  )

  if (results.error || !res)
    return (
      <div className="page page-results">
        {header}
        {caveat}
        <div className="res-status">
          {results.error ? (
            <ErrorNote error={results.error} onRetry={results.reload} />
          ) : (
            <Spinner label="Reading the saved evaluations…" />
          )}
        </div>
      </div>
    )

  const superseded = res.superseded ?? []
  const m = METRIC[metric]
  // the study's final fill, not the Explorer's default (v2, chosen after the study): this page scores the study
  const finalFill = studyFill(meta.data?.checkpoints.fusion)
  const nameOf = (run: string) => runLabel(run, finalFill)
  const primary = primaryBenchmark(res.landcover, meta.data?.checkpoints.classifier.default)
  const otherBenches = res.landcover.filter((b) => b !== primary)
  const inputsOf = new Map(res.fusion_eval.map((e) => [e.run, runInputs(e)]))

  // ---- Fig. 1: the key runs by default, every run on request
  const gains = fillGains(res.fusion_eval, lv, metric)
  const key = keyRuns(res.fusion_eval, {
    fill: finalFill,
    benchFusion: primary?.fusion,
  })
  const keyGains = gains.filter((g) => key.has(g.run))
  const nFinal = finalFillSeeds(
    keyGains.map((g) => g.run),
    finalFill,
  )
  const canCurate = keyGains.length > 1 && keyGains.length < gains.length
  const shown = canCurate && runsShown === 'key' ? keyGains : gains
  const blue = SLOTS[theme][0]
  const gainRows: DotRow[] = shown.map((g) => ({
    id: g.run,
    label: nameOf(g.run),
    value: g.mean,
    ci: g.ci95,
    color: inputsOf.get(g.run) === 'sar+optical' ? blue : REFERENCE[theme],
    tip: [
      ['Run ID', <span className="mono">{g.run}</span>],
      ['Inputs', inputsOf.get(g.run) ?? '—'],
      ['Sites', g.n_aois ?? '?'],
      ['AOI‑level 95% CI', fmtCI(g.aoi_ci95, 2)],
      ['p (gain ≤ 0), AOI', fmtP(g.p_aoi)],
      ['Scenes with a gain', g.scenes_with_gain !== null ? `${g.scenes_with_gain} / ${g.n_scenes}` : '—'],
    ],
  }))

  // ---- the answer band: values straight from the saved evaluations, at this level and metric
  const final = fillGainOf(gains, finalFill)
  const best = gains.find((g) => inputsOf.get(g.run) === 'sar+optical') ?? null
  const lead = final ?? best
  const pair = radarAblation(gains, res.fusion_eval)
  const lc = landcoverAnswer(primary, lv)
  const gainCell = (label: string, g: RunGain): BandCell => ({
    label,
    value: fmtSigned(g.mean, m.digits),
    unit: m.unit,
    sub: <SceneCI ci={g.ci95} digits={m.digits} />,
    title: `${nameOf(g.run)} (${g.run})`,
  })
  const cells: BandCell[] = []
  if (lead) cells.push(gainCell(final ? `${nameOf(lead.run)} − Gaussian` : 'Best fusion run − Gaussian', lead))
  if (pair) cells.push(gainCell('Ablation: with radar − Gaussian', pair.withSar), gainCell('Same model, no radar − Gaussian', pair.noSar))
  if (lc?.vsGaussian)
    cells.push({
      label: `Land cover: ${fillName(lc.fusion)} fill − Gaussian`,
      value: fmtSigned(lc.vsGaussian.diff, 3),
      unit: 'mIoU',
      sub: <SceneCI ci={lc.vsGaussian.ci95} digits={3} />,
      title: `${primary?.name} benchmark, fusion fill ${lc.fusion}, trained classifier`,
    })
  if (lc?.noFill)
    cells.push({
      label: `Land cover: no fill − ${fillName(lc.fusion)} fill`,
      value: fmtSigned(lc.noFill.diff, 3),
      unit: 'mIoU',
      sub: <SceneCI ci={lc.noFill.ci95} digits={3} />,
      title: `${primary?.name} benchmark, cloud‑aware classifier vs fusion fill ${lc.fusion}`,
    })

  const hasDownstream = res.fusion_eval.some((e) => e.levels[lv]?.downstream && Object.keys(e.levels[lv].downstream).length)

  return (
    <div className="page page-results">
      {header}
      {caveat}

      <JumpNav
        items={[
          { id: 'res-fig1', label: 'Gap‑filling quality' },
          { id: 'res-fig2', label: 'Land cover' },
          ...(res.robustness && res.robustness.rows.length > 0 ? [{ id: 'res-fig3', label: 'How far the gain carries' }] : []),
          { id: 'res-more', label: 'More detail' },
        ]}
      />

      <Disclosure summary="How to read this">
        <ul className="res-notes">
          <li>
            Fig. 1: each dot is a run’s mean gain over the Gaussian fill on the hidden pixels; the whisker is its scene‑bootstrap 95% CI.
            Hover a row for its run ID and the site‑level (AOI) interval.
          </li>
          <li>
            Clouds are synthetic, so every fill is scored against the real cloud‑free optical image. The one exception is the real‑cloud
            row of Fig. 3: there the reference is a clear image within 15 days, so part of the error is real change between the dates.
          </li>
          {gains.some((g) => inputsOf.get(g.run) === 'sar only') && (
            <li>
              SAR‑only runs (no optical input at all) are far below the Gaussian fill and are drawn as edge markers so the scale stays
              readable for the rest.
            </li>
          )}
          {res.fusion_eval.some((e) => searchRunName(e.run)) && (
            <li>Stage A search runs are named by depth (D) and base width (W), fusion point, loss, refinement head if any, and seed.</li>
          )}
          {superseded.length > 0 && (
            <li>
              Runs whose ID starts with E_ are shown once, from their Stage E rescore (composite SSIM added, downstream scores redone with
              the P2 classifier); the {superseded.length} original files they replace are listed under Data sources.
            </li>
          )}
          <li>
            Fig. 2: mIoU agreement with Dynamic World on the hidden pixels. Its intervals are per scene; the claims in docs/claims.md use
            site‑level intervals.
          </li>
        </ul>
      </Disclosure>

      {cells.length > 0 && (
        <div className="res-band-wrap">
          <section className="stat-row res-band" aria-label={`Key results, ${levelLabel(lv)}`}>
            {cells.map((c) => (
              <div key={c.label} className="stat" title={c.title}>
                <span className="label">{c.label}</span>
                <span className="value">
                  {c.value}
                  <small>{c.unit}</small>
                </span>
                <span className="sub">{c.sub}</span>
              </div>
            ))}
          </section>
          <p className="res-cap res-band-note">
            Each number is one saved run at {levelLabel(lv)}, with a scene‑level 95% interval. The claims in docs/claims.md pool seeds and
            use site‑level intervals, so their numbers can differ.
          </p>
        </div>
      )}

      {/* ---------------------------------------------------------------- Fig. 1: fill quality */}
      <section className="section res-fig" aria-labelledby="res-fig1">
        <div className="section-head">
          <div className="stack gap-4">
            <FigTitle n={1} id="res-fig1">
              Gap‑filling quality: gain over the Gaussian fill
            </FigTitle>
            <p className="res-cap">
              Gain of each trained fill over the Gaussian fill on the hidden pixels, with the scene‑bootstrap 95% CI. Right of zero = better
              than Gaussian.
            </p>
          </div>
          <div className="res-controls">
            {canCurate && (
              <Segmented
                size="small"
                label="Runs shown"
                value={runsShown}
                onChange={setRunsShown}
                options={[
                  { value: 'key', label: `Key runs (${keyGains.length})` },
                  { value: 'all', label: `All runs (${gains.length})` },
                ]}
              />
            )}
            <Segmented
              size="small"
              label="Metric"
              value={metric}
              onChange={setMetric}
              options={(Object.keys(METRIC) as Metric[]).map((k) => ({
                value: k,
                label: METRIC[k].label,
              }))}
            />
          </div>
        </div>
        {metric === 'ssim_composite' && (
          <p className="res-cap res-cap-note">
            Composite SSIM: the visible pixels are set to the real image before SSIM is taken, so only the filled pixels and their seams can
            differ. Runs scored before it was added (the Stage E rescore) have no composite SSIM and are left out.
          </p>
        )}
        {gainRows.length ? (
          <div className="panel card res-panel">
            <div className="res-chart-head">
              <div className="legend">
                <span>
                  <i className="swatch round" style={{ background: blue }} /> SAR + optical
                </span>
                <span>
                  <i className="swatch round" style={{ background: REFERENCE[theme] }} /> ablation (no SAR, or SAR only)
                </span>
              </div>
              <p className="res-shown">
                {shown === keyGains && canCurate
                  ? `Key runs: ${nFinal ? `the study’s final fill (${nFinal} ${nFinal === 1 ? 'seed' : 'seeds'}), ` : ''}the fills in the land‑cover benchmark, and each radar ablation next to the same model with radar.`
                  : `All ${gains.length} evaluated runs at ${levelLabel(lv)}.`}
                {shown.some((g) => isP1Run(g.run)) && ' P1 marks early runs whose checkpoint was picked on validation, so their gain is optimistic.'}
                {defaultIsNotStudy(meta.data?.checkpoints.fusion) &&
                  res.program_m &&
                  ' The Explorer’s default fill was chosen after the study; its scores are under More detail, post‑hoc search.'}
              </p>
            </div>
            <DotCIChart
              rows={gainRows}
              labelWidth={300}
              valueHead={metric === 'psnr' ? 'Gain, dB' : 'Gain'}
              domain={gainDomain(gains.filter((g) => inputsOf.get(g.run) !== 'sar only'))}
              unit={metric === 'psnr' ? 'dB' : ''}
              digits={m.digits}
              ariaLabel={`${m.label} gain over the Gaussian fill per run, ${levelLabel(lv)}`}
            />
            <Disclosure summary={`Table: fill quality per run (${res.fusion_eval.filter((e) => e.levels[lv]).length})`}>
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Run</th>
                      <th>Inputs</th>
                      <th className="num">PSNR fill</th>
                      <th className="num">PSNR Gaussian</th>
                      <th className="num">PSNR mean</th>
                      <th className="num">SSIM fill</th>
                      <th className="num">Composite SSIM fill</th>
                      <th className="num">RMSE fill</th>
                      <th className="num">SAM fill (°)</th>
                      <th className="num">Gain [95% CI]</th>
                      <th className="num">p (AOI)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {res.fusion_eval.map((e) => {
                      const L = e.levels[lv]
                      if (!L) return null
                      const g = L.gain[metric]
                      return (
                        <tr key={e.file}>
                          <td>
                            <RunCell run={e.run} name={nameOf(e.run)} />
                          </td>
                          <td className="muted small">{inputsOf.get(e.run)}</td>
                          <td className="num">{fmtNum(L.overall.model?.psnr, 2)}</td>
                          <td className="num">{fmtNum(L.overall.gaussian_fill?.psnr, 2)}</td>
                          <td className="num">{fmtNum(L.overall.mean_fill?.psnr, 2)}</td>
                          <td className="num">{fmtNum(L.overall.model?.ssim, 3)}</td>
                          <td className="num">{fmtNum(L.overall.model?.ssim_composite, 3)}</td>
                          <td className="num">{fmtNum(L.overall.model?.rmse, 4)}</td>
                          <td className="num">{fmtNum(L.overall.model?.sam_deg, 2)}</td>
                          <td className="num">
                            {fmtSigned(g?.mean, m.digits)} <span className="faint">{fmtCI(g?.ci95, m.digits)}</span>
                          </td>
                          <td className="num">{fmtP(g?.p_aoi)}</td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            </Disclosure>
          </div>
        ) : metric === 'ssim_composite' && res.fusion_eval.some((e) => e.levels[lv]) ? (
          <Empty title="No run at this level has a composite SSIM">
            It was added in the Stage E rescore; earlier evaluations have only the plain SSIM.
          </Empty>
        ) : (
          <Empty title="No fusion evaluation for this level">Appears when logs/eval_*_val.json exists.</Empty>
        )}
      </section>

      {/* ---------------------------------------------------------------- Fig. 2: land cover */}
      <section className="section res-fig" aria-labelledby="res-fig2">
        <div className="section-head">
          <div className="stack gap-4">
            <FigTitle n={2} id="res-fig2">
              Land cover after filling
            </FigTitle>
            <p className="res-cap">
              mIoU agreement with Dynamic World on the hidden pixels. A better fill only matters if the land‑cover map gets better.
            </p>
          </div>
        </div>
        {primary ? (
          <div className="panel card res-panel">
            <BenchmarkBlock
              bench={primary}
              level={lv}
              note={
                finalFill && finalFillSeeds(primary.fusion.filter((f): f is string => !!f), finalFill) === 0
                  ? 'Its fusion fills are earlier models, from before the architecture search; the final fill of Fig. 1 is not in this benchmark.'
                  : undefined
              }
            />
          </div>
        ) : (
          <Empty title="No land-cover benchmark yet">Appears when logs/landcover_benchmark_*_val.json exists.</Empty>
        )}
        {(otherBenches.length > 0 || hasDownstream) && (
          <div className="res-folds">
            {otherBenches.map((b) => (
              <Disclosure key={b.file} summary={benchmarkSummary(b, primary)}>
                <div className="panel card res-panel">
                  <BenchmarkBlock bench={b} level={lv} />
                </div>
              </Disclosure>
            ))}
            {hasDownstream && (
              <Disclosure summary="Table: land cover per fusion run (classifier on each fill)">
                <DownstreamTable evals={res.fusion_eval} level={lv} nameOf={nameOf} />
              </Disclosure>
            )}
          </div>
        )}
      </section>

      {/* ---------------------------------------------------------------- Fig. 3: beyond the validation masks */}
      {res.robustness && res.robustness.rows.length > 0 && (
        <section className="section res-fig" aria-labelledby="res-fig3">
          <div className="section-head">
            <div className="stack gap-4">
              <FigTitle n={3} id="res-fig3">
                How far the gain carries
              </FigTitle>
              <p className="res-cap">
                {res.robustness.metric}. One dot per training seed of the final fill, with its 95% interval over sites (over the 6 regions for
                LORO). Right of zero = better than the Gaussian fill. {res.robustness.note}
              </p>
            </div>
          </div>
          <div className="panel card res-panel">
            <DotCIChart
              rows={ROBUST_ORDER.flatMap((g) =>
                res.robustness!.rows
                  .filter((r) => r.group === g)
                  .sort((a, b) => a.seed - b.seed)
                  .map((r, i) => ({
                    id: `${g}-${r.seed}`,
                    label: i === 0 ? ROBUST_SHORT[g] : '',
                    // the verdict rides in the first part: on a phone the chart keeps only that part
                    sub: [`seed ${r.seed}, ${r.verdict ?? (r.ci ? 'no verdict saved' : 'point value')}`, r.n_scenes ? `${r.n_scenes} scenes` : null]
                      .filter(Boolean)
                      .join(' · '),
                    value: r.value,
                    ci: r.ci && r.ci[0] !== null && r.ci[1] !== null ? ([r.ci[0], r.ci[1]] as [number, number]) : null,
                    color: blue,
                    tip: [
                      ['Check', ROBUST_SHORT[g]],
                      ['Verdict', r.verdict ?? '—'],
                      ['Interval over', r.cluster === 'region' ? '6 regions' : r.cluster === 'aoi' ? `${r.n_clusters ?? '?'} sites` : 'none (point value)'],
                      ['File', <span className="mono">{r.source}</span>],
                    ],
                  })),
              )}
              labelWidth={220}
              unit="dB"
              valueHead="Gain, dB"
              digits={2}
              ariaLabel="PSNR gain of the final fill over the Gaussian fill: validation, real clouds, unseen regions, radar missing"
            />
            <ul className="res-notes res-notes-wide">
              {robustnessReadings(res.robustness).map((x) => (
                <li key={x.id}>
                  <b>{x.title}.</b> {x.text}
                </li>
              ))}
            </ul>
            {(res.robustness.errors.length > 0 || res.robustness.missing.length > 0) && (
              <p className="res-cap res-cap-note">
                Not read: {[...res.robustness.missing, ...res.robustness.errors.map((e) => `${e.file} (${e.error})`)].join('; ')}.
              </p>
            )}
          </div>
        </section>
      )}

      {/* ---------------------------------------------------------------- the rest, folded: one click each */}
      <section className="section res-more" aria-labelledby="res-more">
        <h2 id="res-more" className="title-m">
          More detail
        </h2>
        <div className="res-folds">
          <Disclosure summary="Classifier benchmark">
            {res.classifier_benchmark.length ? (
              <div className="stack gap-16">
                {res.classifier_benchmark.map((b) => (
                  <div key={b.file} className="panel card res-panel">
                    <BenchmarkBlock bench={b} level={lv} titled />
                  </div>
                ))}
              </div>
            ) : (
              <Empty title="Not produced yet">Appears automatically when logs/classifier_benchmark_*_val.json is written.</Empty>
            )}
          </Disclosure>

          <Disclosure summary="Stage A architecture search">
            <div className="stack gap-12">
              <p className="res-cap">Successive halving on the selection slice (train AOIs, protocol P2).</p>
              {res.stage_a && res.stage_a.runs.length ? (
                <RunsTable runs={res.stage_a.runs} sortByPsnr />
              ) : (
                <Empty title="No Stage A results yet">
                  Runs appear here as logs/stageA/*.json files are written by the training program.
                </Empty>
              )}
              {res.stage_a && Object.keys(res.stage_a.deciders).length > 0 && (
                <div className="stack gap-8">
                  <h3 className="title-s">Decisions so far</h3>
                  {Object.entries(res.stage_a.deciders).map(([k, v]) => (
                    <div key={k} className="small res-decision">
                      <span className="mono">{k}</span>: <span className="muted mono xs">{JSON.stringify(v).slice(0, 400)}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </Disclosure>

          {res.program_m && (
            <Disclosure summary="Post-hoc search for a better fill (program M)">
              <ProgramMBlock pm={res.program_m} />
            </Disclosure>
          )}

          <Disclosure summary="Training runs">
            <div className="stack gap-12">
              <p className="res-cap">Summaries written at training time (selection slice for P2 runs, val for P1 runs).</p>
              {res.training_runs.length ? (
                <RunsTable runs={res.training_runs} />
              ) : (
                <Empty title="No training summaries">logs/p2_*.json and logs/e0*.json</Empty>
              )}
            </div>
          </Disclosure>

          <Disclosure summary="Change stories">
            <div className="stack gap-16">
              <p className="res-cap">
                Known land‑cover changes: does the classifier's class‑fraction change point the same way as Dynamic World's?
              </p>
              {res.stories.length ? (
                res.stories.map((f) => (
                  <div key={f.file} className="stack gap-8">
                    <h3 className="title-s">
                      {f.name} <span className="small muted">· {f.ckpt}</span>
                    </h3>
                    <div className="panel res-table">
                      <div className="table-wrap">
                        <table className="table">
                          <thead>
                            <tr>
                              <th>Site</th>
                              <th>Class</th>
                              <th className="num">Classifier Δ</th>
                              <th className="num">Dynamic World Δ</th>
                              <th>Direction</th>
                              <th>Period</th>
                              <th>Held out</th>
                            </tr>
                          </thead>
                          <tbody>
                            {f.stories.map((s) => (
                              <tr key={s.aoi}>
                                <td>{prettyAoi(s.aoi)}</td>
                                <td>{s.class}</td>
                                <td className="num">{fmtPp(s.clf_delta)}</td>
                                <td className="num">{fmtPp(s.dw_delta)}</td>
                                <td>{s.pass ? 'agrees' : 'disagrees'}</td>
                                <td className="small nowrap">
                                  {s.first ? fmtDate(s.first) : '?'} to {s.last ? fmtDate(s.last) : '?'}
                                </td>
                                <td className="muted">{s.held_out ? 'yes' : 'no'}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <Empty title="No change stories">logs/story_*.json</Empty>
              )}
            </div>
          </Disclosure>

          {(res.missing.length > 0 || res.errors.length > 0 || superseded.length > 0) && (
            <Disclosure
              summary={`Data sources: ${res.missing.length} not yet produced, ${res.errors.length} unreadable${
                superseded.length ? `, ${superseded.length} replaced by a rescore` : ''
              }`}
            >
              <ul className="res-sources small">
                {superseded.map((s) => (
                  <li key={s.file} className="muted">
                    Replaced by its rescore: <span className="mono xs">{s.file}</span> → <span className="mono xs">{s.by}</span>
                  </li>
                ))}
                {res.missing.map((x) => (
                  <li key={x} className="muted">
                    Not yet produced: <span className="mono xs">{x}</span>
                  </li>
                ))}
                {res.errors.map((e) => (
                  <li key={e.file} className="muted">
                    Could not read <span className="mono xs">{e.file}</span>: {e.error}
                  </li>
                ))}
              </ul>
            </Disclosure>
          )}
        </div>
      </section>
    </div>
  )
}

interface BandCell {
  label: string
  value: string
  unit: string
  sub: ReactNode
  title?: string
}

/** "scene CI [+0.41, +0.98]": the word in the text face, the interval in mono. */
function SceneCI({ ci, digits }: { ci: [number, number] | null; digits: number }) {
  return (
    <>
      <span>scene CI</span>
      <span className="mono">{fmtCI(ci, digits)}</span>
    </>
  )
}

/** A run as a person says it, with its ID underneath, so the chart's names and the logs' IDs meet in the tables. */
function RunCell({ run, name }: { run: string; name: string }) {
  return (
    <span className="res-run">
      <span>{name}</span>
      <span className="mono xs faint">{run}</span>
    </span>
  )
}

/** Axis domain from the comparable runs (always including 0), padded; SAR-only outliers then sit off scale. */
function gainDomain(gs: { mean: number | null; ci95: [number, number] | null }[]): [number, number] | undefined {
  const v = gs.flatMap((g) => [g.mean, ...(g.ci95 ?? [])]).filter((x): x is number => typeof x === 'number' && Number.isFinite(x))
  if (!v.length) return undefined
  const lo = Math.min(0, ...v)
  const hi = Math.max(0, ...v)
  const pad = (hi - lo || 1) * 0.08
  return [lo - pad, hi + pad]
}

/** Short ID lists (a benchmark's classifier and fills) in mono; long ones are left to the contrast table. */
function IdList({ ids }: { ids: (string | null)[] }) {
  const list = ids.filter((x): x is string => !!x)
  return (
    <>
      {list.map((id, i) => (
        <span key={id}>
          {i > 0 && ', '}
          <span className="mono">{id}</span>
        </span>
      ))}
    </>
  )
}

function BenchmarkBlock({ bench, level, titled, note }: { bench: Benchmark; level: string; titled?: boolean; note?: string }) {
  const theme = useTheme()
  const L = bench.levels[level]
  const kind = bench.kind === 'landcover' ? 'Land‑cover benchmark' : 'Classifier benchmark'
  if (!L) return <Empty title={`${kind} ${bench.name}: no ${levelLabel(level)} results`} />
  const trained = L.rows.filter((r) => r.classifier !== 'rule')
  const rule = L.rows.filter((r) => r.classifier === 'rule')
  // with one trained classifier its ID is said once, in the line above the chart, not in every row
  const oneClassifier = new Set(trained.map((r) => r.classifier)).size <= 1
  const ordered = orderSeries([...trained, ...rule], (r) => r.pipeline)
  const colors = (() => {
    try {
      return seriesColors([...new Set(ordered.map((r) => r.pipeline))], theme)
    } catch {
      return {} as Record<string, string>
    }
  })()
  const rows: DotRow[] = ordered.map((r) => ({
    id: r.key,
    label: pipelineLabel(r.pipeline),
    sub: `${r.classifier === 'rule' ? 'rule‑based' : oneClassifier ? 'trained' : classifierLabel(r.classifier)} classifier${
      isNum(r.n) && r.n > 1 ? `, mean of ${r.n} runs` : ''
    }`,
    value: r.hidden,
    ci: r.hidden_ci95,
    color: colors[r.pipeline] ?? REFERENCE[theme],
    tip: [
      ['Pipeline', <span className="mono">{r.key}</span>],
      ['mIoU, whole scene', fmtNum(r.whole, 3)],
      ['Seed spread (sd)', fmtNum(r.hidden_std, 3)],
    ],
  }))
  const siteCI = L.contrasts.some((c) => c.aoi_ci95)
  const pCol = pColumn(L.contrasts)
  const allSaved = L.contrasts.length > 0 && L.contrasts.every((c) => c.verdict)
  const shortLists = bench.classifiers.length <= 6 && bench.fusion.length <= 6
  return (
    <div className="stack gap-16">
      {titled && (
        <h3 className="title-s">
          {kind} <span className="mono">{bench.name}</span>
        </h3>
      )}
      <p className="res-bench-meta">
        {!titled && (
          <>
            <span className="mono">{bench.name}</span> ·{' '}
          </>
        )}
        <span className="mono">{bench.n_scenes ?? '?'}</span> scene‑levels
        {shortLists && (
          <>
            {' '}
            · classifier <IdList ids={bench.classifiers} /> · fills <IdList ids={bench.fusion} />
          </>
        )}
        {note && <>. {note}</>}
      </p>
      <DotCIChart
        rows={rows}
        zero={false}
        digits={3}
        labelWidth={280}
        valueHead="mIoU"
        ariaLabel={`mIoU agreement with Dynamic World by pipeline, ${levelLabel(level)}`}
      />
      {L.contrasts.length > 0 && (
        <div className="stack gap-8">
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Contrast (mIoU, A − B)</th>
                  <th>Classifier</th>
                  <th className="num">Difference</th>
                  <th className="num">95% CI, scene</th>
                  {siteCI && <th className="num">95% CI, site</th>}
                  <th
                    className="num"
                    title="Two-sided bootstrap p (Holm/BH-adjusted when available), or the one-sided probability that the difference is at most zero"
                  >
                    {pCol.head}
                  </th>
                  <th>Reading</th>
                </tr>
              </thead>
              <tbody>
                {L.contrasts.map((c) => (
                  <tr key={c.name}>
                    <td title={c.name}>
                      <WithIds text={contrastLabel(c.name)} />
                    </td>
                    <td className="muted small">
                      {oneClassifier && /\strained:/.test(c.name) ? 'trained' : classifierLabel(c.name.split(/\s[|@]\s/)[1] ?? '')}
                    </td>
                    <td className="num">{fmtSigned(c.diff, 3)}</td>
                    <td className="num">{fmtCI(c.ci95, 3)}</td>
                    {siteCI && <td className="num">{fmtCI(c.aoi_ci95, 3)}</td>}
                    <td className="num">
                      {c.p_adj !== null || c.p !== null ? (
                        fmtP(c.p_adj ?? c.p)
                      ) : c.p_le_0 !== null ? (
                        <span>
                          {pCol.mixed && 'P(A − B ≤ 0) '}
                          {fmtP(c.p_le_0)}
                        </span>
                      ) : (
                        '—'
                      )}
                    </td>
                    <td className="small">{contrastReading(c)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="res-note">
            {allSaved
              ? 'Readings are the site‑level verdicts saved with the benchmark (real, suggestive or noise), as in docs/claims.md.'
              : 'Intervals here are per scene; the claims use site-level intervals (docs/claims.md).'}
          </p>
        </div>
      )}
    </div>
  )
}

/** The classifier run on each run's fill. P1 rows (e01 to e06) were scored with classifier_dw, so they sit apart. */
function DownstreamTable({ evals, level, nameOf }: { evals: FusionEval[]; level: string; nameOf: (run: string) => string }) {
  const withLevel = evals.filter((e) => e.levels[level])
  const current = withLevel.filter((e) => !isP1Run(e.run))
  const p1 = withLevel.filter((e) => isP1Run(e.run))
  const row = (e: FusionEval) => {
    const L = e.levels[level]
    const d = L.downstream
    return (
      <tr key={e.file}>
        <td>
          <RunCell run={e.run} name={nameOf(e.run)} />
        </td>
        <td className="num">{fmtNum(d.true_optical, 3)}</td>
        <td className="num">{fmtNum(d.model, 3)}</td>
        <td className="num">{fmtNum(d.gaussian_fill, 3)}</td>
        <td className="num">{fmtNum(d.mean_fill, 3)}</td>
        <td className="num">{fmtNum(d.cloud_masked_sar_fallback, 3)}</td>
        <td className="num">
          {fmtSigned(L.downstream_gain?.mean, 3)} <span className="faint">{fmtCI(L.downstream_gain?.ci95, 3)}</span>
        </td>
      </tr>
    )
  }
  return (
    <div className="panel res-table">
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>Run</th>
              <th className="num">True optical</th>
              <th className="num">Fusion fill</th>
              <th className="num">Gaussian fill</th>
              <th className="num">Mean fill</th>
              <th className="num">SAR fallback</th>
              <th className="num">Fusion − Gaussian [95% CI]</th>
            </tr>
          </thead>
          <tbody>{current.map(row)}</tbody>
          {p1.length > 0 && (
            <tbody>
              <tr className="res-group">
                <th colSpan={7} scope="rowgroup">
                  P1 runs (superseded): scored with classifier_dw, which was chosen on validation and is not used in the claims.
                </th>
              </tr>
              {p1.map(row)}
            </tbody>
          )}
        </table>
      </div>
    </div>
  )
}

/** Program M: each candidate recipe against the same-seed Stage A model, one line per seed in each cell. */
function ProgramMBlock({ pm }: { pm: ProgramM }) {
  const lead = programMLead(pm)
  const seeds = (cells: MCell[]) =>
    cells.length ? (
      <span className="stack gap-4">
        {cells.map((c) => (
          <span key={c.seed} className="res-m-cell" title={c.source}>
            <span className="nowrap">
              <span className="muted">
                s{c.seed}
                {c.after ? '*' : ''}
              </span>{' '}
              {mCellText({ ...c, verdict: null })}
            </span>{' '}
            {c.verdict && <span className="res-m-verdict">{c.verdict}</span>}
          </span>
        ))}
      </span>
    ) : (
      <span className="faint">not run</span>
    )
  const loro = pm.loro
  return (
    <div className="stack gap-12">
      {lead && <p className="res-cap">{lead}</p>}
      <div className="table-wrap">
        <table className="table res-m-table">
          <caption className="sr-only">Candidate recipes minus the same-seed Stage A model, PSNR on the hidden pixels, dB</caption>
          <thead>
            <tr>
              <th scope="col">Recipe</th>
              <th scope="col">Validation, synthetic</th>
              <th scope="col">Real clouds</th>
              <th scope="col">Current radar missing</th>
            </tr>
          </thead>
          <tbody>
            {pm.candidates.map((c) => (
              <tr key={c.id}>
                <th scope="row">
                  {c.recipe}
                  <span className="mono xs muted res-m-id">{c.id}</span>
                  <span className="res-m-id small">
                    {c.winner ? <b>Chosen as v2</b> : c.qualifies ? 'Qualifies' : <span title={c.reasons.join('; ')}>Fails the rule</span>}
                  </span>
                </th>
                <td>{seeds(c.val)}</td>
                <td>{seeds(c.real)}</td>
                <td>{seeds(c.radar)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {(() => {
        const w = pm.candidates.find((c) => c.winner)
        return w?.landcover?.length ? (
          <p className="res-cap">
            Land cover on v2&rsquo;s fill against the Stage A fill (the classifier&rsquo;s mIoU on the hidden pixels,
            agreement with Dynamic World):{' '}
            {w.landcover.map((x) => `seed ${x.seed}${x.after ? '*' : ''} ${mCellText(x, 3)}`).join('; ')}.
          </p>
        ) : null
      })()}
      {loro && loro.seeds.length > 0 && (
        <p className="res-cap">
          LORO, v2 − Stage A recipe
          {isNum(loro.seeds[0].n_baseline_seeds) ? ` (mean of its ${loro.seeds[0].n_baseline_seeds} LORO seeds)` : ''}, pooled over the
          held‑out scenes with the region interval:{' '}
          {[...loro.seeds, ...(loro.later ?? [])].map(loroSeedText).join('; ')}.
        </p>
      )}
      <p className="res-cap res-cap-note">
        {pm.candidates.some((c) => [...c.val, ...c.real, ...c.radar].some((x) => x.after)) || loro?.later?.length
          ? '* Seed added after the decision, descriptive only. '
          : ''}
        {pm.note ?? ''}{' '}
        {loro?.rule ? `Keep rule: ${loro.rule}.` : ''} Files: <span className="mono">{pm.source}</span> and logs/postP5/stats/.
      </p>
      {(pm.errors.length > 0 || pm.missing.length > 0) && (
        <p className="res-cap res-cap-note">Not read: {[...pm.missing, ...pm.errors.map((e) => `${e.file} (${e.error})`)].join('; ')}.</p>
      )}
    </div>
  )
}

function RunsTable({ runs, sortByPsnr }: { runs: TrainingRun[]; sortByPsnr?: boolean }) {
  const main = (r: TrainingRun) => r.metrics.trained_crcdnet ?? Object.values(r.metrics)[0] ?? {}
  const list = sortByPsnr ? [...runs].sort((a, b) => (main(b).psnr ?? -1) - (main(a).psnr ?? -1)) : runs
  return (
    <div className="panel res-table">
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>Run</th>
              <th>Protocol</th>
              <th>Config</th>
              <th className="num">PSNR</th>
              <th className="num">vs Gaussian</th>
              <th className="num">SSIM</th>
              <th className="num">Params</th>
              <th className="num">Train time</th>
            </tr>
          </thead>
          <tbody>
            {list.map((r) => {
              const mm = main(r)
              const g = r.metrics.gaussian_fill_no_sar?.psnr
              const cfg = r.config
              return (
                <tr key={r.file}>
                  <td className="mono small">{r.name}</td>
                  <td className="muted small">
                    {r.protocol} · {r.metrics_on}
                  </td>
                  <td className="muted xs mono">
                    {[
                      cfg.arch,
                      cfg.depth && `d${cfg.depth}`,
                      cfg.base && `w${cfg.base}`,
                      cfg.fusion,
                      cfg.loss,
                      cfg.use_sar === false && 'no SAR',
                      cfg.use_optical === false && 'no optical',
                    ]
                      .filter(Boolean)
                      .join(' · ')}
                  </td>
                  <td className="num">{fmtNum(mm.psnr, 2)}</td>
                  <td className="num">
                    {mm.psnr !== undefined && g !== undefined && mm.psnr !== null && g !== null ? fmtSigned(mm.psnr - g, 2) : '—'}
                  </td>
                  <td className="num">{fmtNum(mm.ssim, 3)}</td>
                  <td className="num">{fmtInt(r.params)}</td>
                  <td className="num">{fmtSeconds(r.seconds)}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
