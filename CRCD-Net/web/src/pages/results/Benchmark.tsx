import { DotCIChart, type DotRow } from '../../components/charts'
import { Disclosure, Empty, idBreaks, TableWrap, WithIds } from '../../components/ui'
import type { Benchmark, Contrast, Robustness } from '../../lib/api'
import { classifierName } from '../../lib/checkpoints'
import { orderSeries, REFERENCE, seriesColors, SLOTS } from '../../lib/colors'
import { useData } from '../../lib/data'
import { capital, fmtCI, fmtNum, fmtP, fmtSigned, isNum, levelLabel } from '../../lib/format'
import { classifierLabel, contrastLabel, contrastReading, landcoverAnswer, pColumn, pipelineLabel, type MapRun } from '../../lib/results'
import { useTheme } from '../../lib/theme'

/** "nofill vs gaussian | trained:c01" -> ["nofill", "gaussian", "trained:c01"] */
function sides(name: string): [string, string, string] {
  const [pair, clf = ''] = name.split(/\s[|@]\s/)
  const [a = '', b = ''] = pair.split(' vs ')
  return [a.trim(), b.trim(), clf.trim()]
}

/** The map made after the study's fill, beside the other ways of handling the gap, and what separates them. Every value
 *  in the first chart comes from the study's own evaluation files, so all of them share scenes, clouds and classifier. */
export function StudyMap({ runs, truth, mean, bench, level }: { runs: MapRun[]; truth: number | null; mean: number | null; bench?: Benchmark; level: string }) {
  const theme = useTheme()
  const c = seriesColors(['nofill', 'gaussian', 'mean'], theme)
  const blue = SLOTS[theme][0]
  const grey = REFERENCE[theme]
  const one = (id: string, label: string, value: number | null, color: string): DotRow[] => (isNum(value) ? [{ id, label, value, color }] : [])
  const levels: DotRow[] = [
    ...one('true', 'True image', truth, grey),
    ...one('nofill', 'No fill', runs[0]?.noFill ?? null, c.nofill),
    ...runs.map((r, i) => ({ id: r.run, label: i ? '' : 'The study’s fill', sub: i ? undefined : `${runs.length} training runs`, value: r.fill, color: blue })),
    ...one('gaussian', 'Gaussian fill', runs[0]?.gaussian ?? null, c.gaussian),
    ...one('mean', 'Mean fill', mean, c.mean),
  ]
  const a = landcoverAnswer(bench, level)
  const noFillGauss = bench?.levels[level]?.contrasts.find((x) => /^nofill vs gaussian\s[|@]\s*trained/.test(x.name))
  const diffs: DotRow[] = [
    ...runs.map((r, i) => ({
      id: r.run,
      label: i ? '' : 'Study’s fill − Gaussian',
      sub: i ? undefined : `${runs.length} training runs`,
      value: r.gain,
      ci: r.ci95,
      color: blue,
    })),
    ...(noFillGauss ? [{ id: 'nofill-gaussian', label: 'No fill − Gaussian', value: noFillGauss.diff, ci: noFillGauss.ci95, color: c.nofill }] : []),
    ...(a?.noFill ? [{ id: 'nofill-fill', label: 'No fill − earlier CRCD‑Net', value: a.noFill.diff, ci: a.noFill.ci95, color: c.nofill }] : []),
  ]
  return (
    <div className="eval-pair">
      <div>
        <h3>Agreement on the hidden pixels</h3>
        <DotCIChart rows={levels} zero={false} digits={3} valueHead="mIoU" ariaLabel={`Agreement with Dynamic World (mIoU) after each way of handling the gap, ${levelLabel(level)}`} />
      </div>
      <div>
        <h3>What separates them</h3>
        <DotCIChart rows={diffs} digits={3} valueHead="mIoU" zeroLabel="no difference" ariaLabel={`Differences in agreement (mIoU) with 95% intervals over scenes, ${levelLabel(level)}`} />
      </div>
    </div>
  )
}

/** "Over sites, the stricter test, the gain is real in 1 of 3 training runs and suggestive in 2." The saved verdicts are
 *  for 25% cloud, so the sentence says so. */
export function siteVerdicts(rb: Robustness | null | undefined): string | null {
  const rows = rb?.landcover ?? []
  if (!rows.length) return null
  const n = (v: string) => rows.filter((r) => r.verdict === v).length
  const parts = (['real', 'suggestive', 'noise'] as const).filter((v) => n(v)).map((v) => [v, n(v)] as const)
  if (!parts.length) return null
  const [first, ...rest] = parts
  const text = first[1] === rows.length ? `${first[0]} in all ${rows.length} training runs` : `${first[0]} in ${first[1]} of ${rows.length} training runs${rest.map(([v, k]) => `, ${v} in ${k}`).join('')}`
  return `Tested over sites, which is stricter, that gain at 25% cloud is ${text}.`
}

/** One land-cover benchmark: how well the map agrees after each way of handling the gap, and the differences that
 *  matter with their intervals. The trained classifier is drawn; the rule-based one is in the full table. */
export function LandcoverBenchmark({ bench, level, name }: { bench: Benchmark; level: string; name: string }) {
  const theme = useTheme()
  const L = bench.levels[level]
  if (!L) return <Empty title={`No land-cover scores at ${levelLabel(level)}`} />
  const trained = orderSeries(
    L.rows.filter((r) => r.classifier !== 'rule'),
    (r) => r.pipeline,
  )
  const colors = seriesColors([...new Set(trained.map((r) => r.pipeline))], theme)
  const color = (p: string) => colors[p] ?? REFERENCE[theme]
  const rows: DotRow[] = trained
    .map((r) => ({
      id: r.key,
      label: pipelineLabel(r.pipeline),
      sub: isNum(r.n) && r.n > 1 ? `mean of ${r.n} training runs` : undefined,
      value: r.hidden,
      ci: r.hidden_ci95,
      color: color(r.pipeline),
      tip: [
        ['mIoU, whole scene', fmtNum(r.whole, 3)],
        ['Spread over runs', fmtNum(r.hidden_std, 3)],
      ] as [string, string][],
    }))
    .sort((a, b) => (b.value ?? 0) - (a.value ?? 0))
  const diffs: DotRow[] = L.contrasts
    .filter((c) => sides(c.name)[2].startsWith('trained'))
    .map((c) => ({ id: c.name, label: contrastLabel(c.name), value: c.diff, ci: c.ci95, color: color(sides(c.name)[0]) }))
  return (
    <>
      <div className="eval-pair">
        <div>
          <h3>Agreement with Dynamic World, hidden pixels</h3>
          <DotCIChart rows={rows} zero={false} digits={3} valueHead="mIoU" labelWidth={250} ariaLabel={`Agreement with Dynamic World (mIoU) after each way of handling the gap, ${levelLabel(level)}`} />
        </div>
        {diffs.length > 0 && (
          <div>
            <h3>Difference between two of them</h3>
            <DotCIChart rows={diffs} digits={3} valueHead="mIoU" zeroLabel="no difference" labelWidth={250} ariaLabel={`Differences in agreement (mIoU) with 95% intervals, ${levelLabel(level)}`} />
          </div>
        )}
      </div>
      <Contrasts list={L.contrasts} label={`${name}: differences between two fills`} />
    </>
  )
}

/** Every classifier on every way of handling the gap, as one grid: classifiers down, inputs across. */
export function ClassifierGrid({ bench, level }: { bench: Benchmark; level: string }) {
  const { results } = useData()
  const L = bench.levels[level]
  if (!L) return null
  const order = ['true', 'nofill', 'fusion', 'gaussian', 'mean']
  const rank = (p: string) => order.indexOf(p.split(':')[0])
  const pipes = [...new Set(L.rows.map((r) => r.pipeline))].sort((a, b) => rank(a) - rank(b))
  const clfs = [...new Set(L.rows.map((r) => r.classifier))]
  const at = (c: string, p: string) => L.rows.find((r) => r.classifier === c && r.pipeline === p)?.hidden ?? null
  const best = pipes.map((p) => Math.max(...clfs.map((c) => at(c, p) ?? -1)))
  return (
    <div className="stack gap-12">
      <TableWrap>
        <table className="table">
          <caption>
            mIoU agreement with Dynamic World on the hidden pixels at {levelLabel(level)}, mean over training runs. The best classifier for each input is bold.
          </caption>
          <thead>
            <tr>
              <th>Classifier</th>
              {pipes.map((p) => (
                <th key={p} className="num">
                  {pipelineLabel(p)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {clfs.map((c) => (
              <tr key={c}>
                <th scope="row">
                  {plainClassifier(c, results.data?.study?.classifiers)}
                  <small className="id">{idBreaks(classifierLabel(c))}</small>
                </th>
                {pipes.map((p, i) => {
                  const v = at(c, p)
                  return (
                    <td key={p} className="num">
                      {v !== null && v === best[i] ? <b>{fmtNum(v, 3)}</b> : fmtNum(v, 3)}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </TableWrap>
      {L.contrasts.length > 0 && (
        <Disclosure bare summary="Every comparison with its interval" note={`${L.contrasts.length}`}>
          <Contrasts list={L.contrasts} label="Every comparison with its interval" />
        </Disclosure>
      )}
    </div>
  )
}

function plainClassifier(id: string, names?: Record<string, string>): string {
  const name = classifierName(names, classifierLabel(id))
  return name ? capital(name) : classifierLabel(id)
}

function Contrasts({ list, label }: { list: Contrast[]; label: string }) {
  const site = list.some((c) => c.aoi_ci95)
  const saved = list.length > 0 && list.every((c) => c.verdict)
  const p = pColumn(list)
  return (
    <div className="stack gap-12">
      <TableWrap tall label={label}>
        <table className="table">
          <thead>
            <tr>
              <th>A minus B</th>
              <th>Classifier</th>
              <th className="num">Difference, mIoU</th>
              <th className="num">95% interval, scenes</th>
              {site && <th className="num">95% interval, sites</th>}
              <th className="num">{p.head}</th>
              <th>Reading</th>
            </tr>
          </thead>
          <tbody>
            {list.map((c) => (
              <tr key={c.name}>
                <th scope="row">
                  <WithIds text={contrastLabel(c.name)} />
                </th>
                <td>
                  <WithIds text={classifierLabel(sides(c.name)[2]) || '—'} />
                </td>
                <td className="num">{fmtSigned(c.diff, 3)}</td>
                <td className="num">{fmtCI(c.ci95, 3)}</td>
                {site && <td className="num">{fmtCI(c.aoi_ci95, 3)}</td>}
                <td className="num">
                  {c.p_adj !== null || c.p !== null ? fmtP(c.p_adj ?? c.p) : c.p_le_0 !== null ? `${p.mixed ? 'P(A − B ≤ 0) ' : ''}${fmtP(c.p_le_0)}` : '—'}
                </td>
                <td>{contrastReading(c)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </TableWrap>
      <p className="note">
        {saved
          ? 'The readings are the site‑level verdicts saved with the benchmark, as in docs/claims.md.'
          : 'These intervals are over scenes. The claims in docs/claims.md use the wider intervals over sites.'}
      </p>
    </div>
  )
}
