import { motion } from 'framer-motion'
import { useMemo, useState } from 'react'
import { DotCIChart, type DotRow } from '../components/charts'
import { Callout, Disclosure, Empty, ErrorNote, Segmented, Spinner } from '../components/ui'
import type { Benchmark, TrainingRun } from '../lib/api'
import { orderSeries, REFERENCE, seriesColors, SLOTS } from '../lib/colors'
import { useData } from '../lib/data'
import { fmtCI, fmtDate, fmtInt, fmtNum, fmtP, fmtPp, fmtSeconds, fmtSigned, levelLabel, prettyAoi } from '../lib/format'
import { ciVerdict, classifierLabel, contrastLabel, fillGains, levelsOf, pipelineLabel, runInputs, runName, searchRunName } from '../lib/results'
import { useTheme } from '../lib/theme'

// sections stay visible: no scroll-triggered fade (it hid content mid-scroll, in print and in screenshots)
const rise = {}

export function Results() {
  const { results } = useData()
  const theme = useTheme()
  const res = results.data
  const levels = useMemo(() => (res ? levelsOf(res) : []), [res])
  const [level, setLevel] = useState('headline_25')
  const [metric, setMetric] = useState<'psnr' | 'ssim' | 'ssim_composite'>('psnr')
  const lv = levels.includes(level) ? level : levels[0] ?? 'headline_25'

  if (results.error) return <div className="page"><ErrorNote error={results.error} onRetry={results.reload} /></div>
  if (!res) return <div className="page"><Spinner label="Reading logs/…" /></div>

  const superseded = res.superseded ?? []
  const gains = fillGains(res.fusion_eval, lv, metric)
  const inputsOf = new Map(res.fusion_eval.map((e) => [e.run, runInputs(e)]))
  const blue = SLOTS[theme][0]
  const gainRows: DotRow[] = gains.map((g) => ({
    id: g.run,
    label: runName(g.run),
    sub: `${g.run} · ${inputsOf.get(g.run)} · ${g.n_aois ?? '?'} sites`,
    value: g.mean,
    ci: g.ci95,
    color: inputsOf.get(g.run) === 'sar+optical' ? blue : REFERENCE[theme],
    tip: [
      ['AOI‑level 95% CI', fmtCI(g.aoi_ci95, 2)],
      ['p (gain ≤ 0), AOI', fmtP(g.p_aoi)],
      ['Scenes with a gain', g.scenes_with_gain !== null ? `${g.scenes_with_gain} / ${g.n_scenes}` : '—'],
    ],
  }))

  return (
    <div className="page">
      <header className="page-head">
        <div className="stack gap-4">
          <h1 className="page-title">Evaluation</h1>
          <p className="page-sub">Saved evaluations on the validation sites, per synthetic cloud level. Every gain comes with its 95% interval.</p>
        </div>
        {levels.length > 0 && (
          <Segmented label="Synthetic cloud level" value={lv} onChange={setLevel} options={levels.map((l) => ({ value: l, label: levelLabel(l) }))} />
        )}
      </header>
      <Callout>{res.disclaimer}</Callout>

      {/* ---------------------------------------------------------------- fill quality */}
      <motion.section className="section" {...rise}>
        <div className="section-head">
          <div className="stack gap-4">
            <h2 className="fig-title">
              <span className="fig-no">Fig. 1</span>Gap‑filling quality: gain over the Gaussian fill
            </h2>
            <p className="small muted">Gain of each trained fill over the Gaussian fill on the hidden pixels, with the scene‑bootstrap 95% CI. Right of zero = better than Gaussian.</p>
          </div>
          <Segmented
            size="small"
            label="Metric"
            value={metric}
            onChange={setMetric}
            options={[
              { value: 'psnr', label: 'PSNR (dB)' },
              { value: 'ssim', label: 'SSIM' },
              { value: 'ssim_composite', label: 'Composite SSIM' },
            ]}
          />
        </div>
        {metric === 'ssim_composite' && (
          <p className="small muted" style={{ marginTop: -8, marginBottom: 16, maxWidth: '78ch' }}>
            Composite SSIM: the visible pixels are set to the real image before SSIM is taken, so only the filled pixels and their seams can
            differ. Runs scored before it was added (the Stage E rescore) have no composite SSIM and are left out.
          </p>
        )}
        {gainRows.length ? (
          <div className="panel card stack gap-16">
            <div className="legend">
              <span>
                <i className="swatch round" style={{ background: blue }} /> SAR + optical
              </span>
              <span>
                <i className="swatch round" style={{ background: REFERENCE[theme] }} /> ablation (no SAR, or SAR only)
              </span>
            </div>
            <DotCIChart
              rows={gainRows}
              labelWidth={350}
              domain={gainDomain(gains.filter((g) => inputsOf.get(g.run) !== 'sar only'))}
              unit={metric === 'psnr' ? 'dB' : ''}
              digits={metric === 'psnr' ? 2 : 3}
              ariaLabel={`${metric === 'ssim_composite' ? 'Composite SSIM' : metric.toUpperCase()} gain over the Gaussian fill per run`}
            />
            {gains.some((g) => inputsOf.get(g.run) === 'sar only') && (
              <p className="xs faint">
                SAR‑only runs (no optical input at all) are far below the Gaussian fill and are drawn as edge markers so the
                scale stays readable for the rest.
              </p>
            )}
            {gains.some((g) => searchRunName(g.run)) && (
              <p className="xs faint">
                Stage A search runs are named by depth (D) and base width (W), fusion point, loss, refinement head if any, and seed.
              </p>
            )}
            {superseded.length > 0 && (
              <p className="xs faint">
                Runs marked rescored are shown once, from their Stage E rescore (composite SSIM added, downstream scores redone
                with the P2 classifier); the {superseded.length} original files they replace are listed under Data sources.
              </p>
            )}
            <Disclosure summary="Table: fill quality per run">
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
                          <td className="mono small">{e.run}</td>
                          <td className="muted small">{inputsOf.get(e.run)}</td>
                          <td className="num">{fmtNum(L.overall.model?.psnr, 2)}</td>
                          <td className="num">{fmtNum(L.overall.gaussian_fill?.psnr, 2)}</td>
                          <td className="num">{fmtNum(L.overall.mean_fill?.psnr, 2)}</td>
                          <td className="num">{fmtNum(L.overall.model?.ssim, 3)}</td>
                          <td className="num">{fmtNum(L.overall.model?.ssim_composite, 3)}</td>
                          <td className="num">{fmtNum(L.overall.model?.rmse, 4)}</td>
                          <td className="num">{fmtNum(L.overall.model?.sam_deg, 2)}</td>
                          <td className="num">
                            {fmtSigned(g?.mean, metric === 'psnr' ? 2 : 3)} <span className="faint">{fmtCI(g?.ci95, metric === 'psnr' ? 2 : 3)}</span>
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
        ) : (
          metric === 'ssim_composite' && res.fusion_eval.some((e) => e.levels[lv]) ? (
            <Empty title="No run at this level has a composite SSIM">It was added in the Stage E rescore; earlier evaluations have only the plain SSIM.</Empty>
          ) : (
            <Empty title="No fusion evaluation for this level">Appears when logs/eval_*_val.json exists.</Empty>
          )
        )}
      </motion.section>

      {/* ---------------------------------------------------------------- downstream */}
      <motion.section className="section" {...rise}>
        <div className="section-head">
          <div className="stack gap-4">
            <h2 className="fig-title">
              <span className="fig-no">Fig. 2</span>Land cover after filling
            </h2>
            <p className="small muted">mIoU agreement with Dynamic World on the hidden pixels. A better fill only matters if the land‑cover map gets better.</p>
          </div>
        </div>
        {res.landcover.length ? (
          res.landcover.map((b) => <BenchmarkBlock key={b.file} bench={b} level={lv} />)
        ) : (
          <Empty title="No land-cover benchmark yet">Appears when logs/landcover_benchmark_*_val.json exists.</Empty>
        )}
        {res.fusion_eval.some((e) => e.levels[lv]?.downstream && Object.keys(e.levels[lv].downstream).length) && (
          <div className="panel card stack gap-12" style={{ marginTop: 16 }}>
            <h3 className="title-s">Per fusion run (classifier on each fill)</h3>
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
                <tbody>
                  {res.fusion_eval.map((e) => {
                    const L = e.levels[lv]
                    if (!L) return null
                    const d = L.downstream
                    return (
                      <tr key={e.file}>
                        <td className="mono small">{e.run}</td>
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
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </motion.section>

      {/* ---------------------------------------------------------------- the rest, folded: one click each */}
      <section className="section stack gap-8" aria-labelledby="more-detail">
        <h2 id="more-detail" className="title-m">
          More detail
        </h2>
        <p className="small muted" style={{ marginBottom: 8 }}>
          The classifier benchmark, the architecture search, every training run and the change stories.
        </p>
      <Disclosure summary="Classifier benchmark">
        {res.classifier_benchmark.length ? (
          res.classifier_benchmark.map((b) => <BenchmarkBlock key={b.file} bench={b} level={lv} />)
        ) : (
          <Empty title="Not produced yet">Appears automatically when logs/classifier_benchmark_*_val.json is written.</Empty>
        )}
      </Disclosure>

      <Disclosure summary="Stage A architecture search">
        <p className="small muted" style={{ marginBottom: 12 }}>Successive halving on the selection slice (train AOIs, protocol P2).</p>
        {res.stage_a && res.stage_a.runs.length ? (
          <RunsTable runs={res.stage_a.runs} sortByPsnr />
        ) : (
          <Empty title="No Stage A results yet">Runs appear here as logs/stageA/*.json files are written by the training program.</Empty>
        )}
        {res.stage_a && Object.keys(res.stage_a.deciders).length > 0 && (
          <div className="panel card stack gap-8" style={{ marginTop: 12 }}>
            <h3 className="title-s">Decisions so far</h3>
            {Object.entries(res.stage_a.deciders).map(([k, v]) => (
              <div key={k} className="small" style={{ overflowWrap: 'anywhere' }}>
                <span className="mono">{k}</span>: <span className="muted mono xs">{JSON.stringify(v).slice(0, 400)}</span>
              </div>
            ))}
          </div>
        )}
      </Disclosure>

      <Disclosure summary="Training runs">
        <p className="small muted" style={{ marginBottom: 12 }}>Summaries written at training time (selection slice for P2 runs, val for P1 runs).</p>
        {res.training_runs.length ? <RunsTable runs={res.training_runs} /> : <Empty title="No training summaries">logs/p2_*.json and logs/e0*.json</Empty>}
      </Disclosure>

      <Disclosure summary="Change stories">
        <p className="small muted" style={{ marginBottom: 12 }}>Known land‑cover changes: does the classifier's class‑fraction change point the same way as Dynamic World's?</p>
        {res.stories.length ? (
          res.stories.map((f) => (
            <div key={f.file} className="panel card stack gap-12" style={{ marginBottom: 12 }}>
              <h3 className="title-s">
                {f.name} <span className="small muted">· {f.ckpt}</span>
              </h3>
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
                        <td className="small" style={{ whiteSpace: 'nowrap' }}>
                          {s.first ? fmtDate(s.first) : '?'} to {s.last ? fmtDate(s.last) : '?'}
                        </td>
                        <td className="muted">{s.held_out ? 'yes' : 'no'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ))
        ) : (
          <Empty title="No change stories">logs/story_*.json</Empty>
        )}
      </Disclosure>
      </section>

      {(res.missing.length > 0 || res.errors.length > 0 || superseded.length > 0) && (
        <section className="section">
          <Disclosure
            summary={`Data sources: ${res.missing.length} not yet produced, ${res.errors.length} unreadable${
              superseded.length ? `, ${superseded.length} replaced by a rescore` : ''
            }`}
          >
            <div className="stack gap-8 small">
              {superseded.map((s) => (
                <div key={s.file} className="muted">
                  Replaced by its rescore: <span className="mono xs">{s.file}</span> → <span className="mono xs">{s.by}</span>
                </div>
              ))}
              {res.missing.map((m) => (
                <div key={m} className="muted">
                  Not yet produced: <span className="mono xs">{m}</span>
                </div>
              ))}
              {res.errors.map((e) => (
                <div key={e.file} className="muted">
                  Could not read <span className="mono xs">{e.file}</span>: {e.error}
                </div>
              ))}
            </div>
          </Disclosure>
        </section>
      )}
    </div>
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

function BenchmarkBlock({ bench, level }: { bench: Benchmark; level: string }) {
  const theme = useTheme()
  const L = bench.levels[level]
  if (!L) return <Empty title={`${bench.name}: no ${levelLabel(level)} results`} />
  const trained = L.rows.filter((r) => r.classifier !== 'rule')
  const rule = L.rows.filter((r) => r.classifier === 'rule')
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
    sub: `${classifierLabel(r.classifier)} classifier`,
    value: r.hidden,
    ci: r.hidden_ci95,
    color: colors[r.pipeline] ?? REFERENCE[theme],
    tip: [
      ['mIoU, whole scene', fmtNum(r.whole, 3)],
      ['Seed spread (sd)', fmtNum(r.hidden_std, 3)],
    ],
  }))
  return (
    <div className="panel card stack gap-16" style={{ marginBottom: 16 }}>
      <div className="section-head" style={{ marginBottom: 0 }}>
        <h3 className="title-s">
          {bench.kind === 'landcover' ? 'Land‑cover benchmark' : 'Classifier benchmark'} {bench.name}{' '}
          <span className="small muted">· {bench.n_scenes ?? '?'} scene‑levels</span>
        </h3>
      </div>
      <DotCIChart rows={rows} zero={false} digits={3} labelWidth={260} ariaLabel={`mIoU agreement with Dynamic World by pipeline, ${levelLabel(level)}`} />
      {L.contrasts.length > 0 && (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Contrast (mIoU, A − B)</th>
                <th>Classifier</th>
                <th className="num">Difference</th>
                <th className="num">95% CI</th>
                <th className="num" title="Two-sided bootstrap p (Holm/BH-adjusted when available), or the one-sided probability that the difference is at most zero">
                  p
                </th>
                <th>Reading</th>
              </tr>
            </thead>
            <tbody>
              {L.contrasts.map((c) => {
                const v = c.verdict ?? ciVerdict(c.ci95)
                return (
                  <tr key={c.name}>
                    <td>{contrastLabel(c.name)}</td>
                    <td className="muted small">{classifierLabel(c.name.split(/\s[|@]\s/)[1] ?? '')}</td>
                    <td className="num">{fmtSigned(c.diff, 3)}</td>
                    <td className="num">{fmtCI(c.ci95, 3)}</td>
                    <td className="num">
                      {c.p_adj !== null || c.p !== null ? fmtP(c.p_adj ?? c.p) : c.p_le_0 !== null ? <span>P(Δ≤0) {fmtP(c.p_le_0)}</span> : '—'}
                    </td>
                    <td className="small">{v === 'better' ? 'A higher' : v === 'worse' ? 'B higher' : v}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

function RunsTable({ runs, sortByPsnr }: { runs: TrainingRun[]; sortByPsnr?: boolean }) {
  const main = (r: TrainingRun) => r.metrics.trained_crcdnet ?? Object.values(r.metrics)[0] ?? {}
  const list = sortByPsnr ? [...runs].sort((a, b) => (main(b).psnr ?? -1) - (main(a).psnr ?? -1)) : runs
  return (
    <div className="panel card">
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
              const m = main(r)
              const g = r.metrics.gaussian_fill_no_sar?.psnr
              const cfg = r.config
              return (
                <tr key={r.file}>
                  <td className="mono small">{r.name}</td>
                  <td className="muted small">
                    {r.protocol} · {r.metrics_on}
                  </td>
                  <td className="muted xs mono">
                    {[cfg.arch, cfg.depth && `d${cfg.depth}`, cfg.base && `w${cfg.base}`, cfg.fusion, cfg.loss, cfg.use_sar === false && 'no SAR', cfg.use_optical === false && 'no optical']
                      .filter(Boolean)
                      .join(' · ')}
                  </td>
                  <td className="num">{fmtNum(m.psnr, 2)}</td>
                  <td className="num">{m.psnr !== undefined && g !== undefined && m.psnr !== null && g !== null ? fmtSigned(m.psnr - g, 2) : '—'}</td>
                  <td className="num">{fmtNum(m.ssim, 3)}</td>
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
