import type { ReactNode } from 'react'
import type { FusionEval, MCandidate, MCell, ProgramM, ResultsPayload, TrainingRun } from '../../lib/api'
import { idBreaks, TableWrap } from '../../components/ui'
import { classifierName } from '../../lib/checkpoints'
import { useData } from '../../lib/data'
import { capital, fmtCI, fmtDate, fmtInt, fmtNum, fmtP, fmtPp, fmtSeconds, fmtSigned, isNum, prettyAoi } from '../../lib/format'
import { isP1Run, laterFillStory, lossName, mCellText, regionSpread, runInputs, runName, searchRunName, storyGrid, whyTurnedDown } from '../../lib/results'
import type { Metric } from '../Results'

/** A run as a person says it, with its ID underneath, so the chart's names and the logs' IDs meet in the tables. */
function RunCell({ run, name }: { run: string; name: string }) {
  return (
    <th scope="row">
      {name}
      <small className="id">{idBreaks(run)}</small>
    </th>
  )
}

export function FillTable({ evals, level, metric, digits, nameOf }: { evals: FusionEval[]; level: string; metric: Metric; digits: number; nameOf: (run: string) => string }) {
  const rows = evals.filter((e) => e.levels[level])
  return (
    <TableWrap tall label="Every run and measure">
      <table className="table">
        <thead>
          <tr>
            <th>Run</th>
            <th>Inputs</th>
            <th className="num">Gain, 95% interval over sites</th>
            <th className="num">p, sites</th>
            <th className="num">PSNR, fill</th>
            <th className="num">PSNR, Gaussian</th>
            <th className="num">PSNR, mean fill</th>
            <th className="num">SSIM</th>
            <th className="num">Composite SSIM</th>
            <th className="num">RMSE</th>
            <th className="num">Spectral angle, °</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((e) => {
            const L = e.levels[level]
            const g = L.gain[metric]
            const m = L.overall.model
            return (
              <tr key={e.file}>
                <RunCell run={e.run} name={nameOf(e.run)} />
                <td>{runInputs(e).replace('sar', 'radar').replace('+', ' + ')}</td>
                <td className="num">
                  {fmtSigned(g?.mean, digits)} <span className="faint">{fmtCI(g?.aoi_ci95 ?? g?.ci95, digits)}</span>
                </td>
                <td className="num">{fmtP(g?.p_aoi)}</td>
                <td className="num">{fmtNum(m?.psnr, 2)}</td>
                <td className="num">{fmtNum(L.overall.gaussian_fill?.psnr, 2)}</td>
                <td className="num">{fmtNum(L.overall.mean_fill?.psnr, 2)}</td>
                <td className="num">{fmtNum(m?.ssim, 3)}</td>
                <td className="num">{fmtNum(m?.ssim_composite, 3)}</td>
                <td className="num">{fmtNum(m?.rmse, 4)}</td>
                <td className="num">{fmtNum(m?.sam_deg, 2)}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </TableWrap>
  )
}

/** The classifier run on each run's fill. P1 rows (e01 to e06) were scored with classifier_dw, so they sit apart. */
export function DownstreamTable({ evals, level, nameOf }: { evals: FusionEval[]; level: string; nameOf: (run: string) => string }) {
  const have = evals.filter((e) => e.levels[level])
  const row = (e: FusionEval) => {
    const L = e.levels[level]
    const d = L.downstream
    return (
      <tr key={e.file}>
        <RunCell run={e.run} name={nameOf(e.run)} />
        <td className="num">
          {fmtSigned(L.downstream_gain?.mean, 3)} <span className="faint">{fmtCI(L.downstream_gain?.ci95, 3)}</span>
        </td>
        <td className="num">{fmtNum(d.model, 3)}</td>
        <td className="num">{fmtNum(d.gaussian_fill, 3)}</td>
        <td className="num">{fmtNum(d.mean_fill, 3)}</td>
        <td className="num">{fmtNum(d.cloud_masked_sar_fallback, 3)}</td>
        <td className="num">{fmtNum(d.true_optical, 3)}</td>
      </tr>
    )
  }
  const early = have.filter((e) => isP1Run(e.run))
  return (
    <TableWrap tall>
      <table className="table">
        <caption>mIoU agreement with Dynamic World on the hidden pixels, one classifier run on each fill.</caption>
        <thead>
          <tr>
            <th>Run</th>
            <th className="num">Fill minus Gaussian, 95% interval</th>
            <th className="num">After its fill</th>
            <th className="num">Gaussian fill</th>
            <th className="num">Mean fill</th>
            <th className="num">Radar only under cloud</th>
            <th className="num">True image</th>
          </tr>
        </thead>
        <tbody>{have.filter((e) => !isP1Run(e.run)).map(row)}</tbody>
        {early.length > 0 && (
          <tbody>
            <tr className="group">
              <th colSpan={7} scope="rowgroup">
                <span>Early runs, replaced since: scored with a classifier chosen on validation, and not used in any claim</span>
              </th>
            </tr>
            {early.map(row)}
          </tbody>
        )}
      </table>
    </TableWrap>
  )
}

/** Training runs, each by its name with its ID underneath. The settings that are not in the name get a column only when
 *  the runs differ in them, and so does the place they were scored on. */
export function RunsTable({ runs, byScore }: { runs: TrainingRun[]; byScore?: boolean }) {
  const main = (r: TrainingRun) => r.metrics.trained_crcdnet ?? Object.values(r.metrics)[0] ?? {}
  const gaussian = (r: TrainingRun) => r.metrics.gaussian_fill_no_sar?.psnr
  const differ = (of: (r: TrainingRun) => unknown) => new Set(runs.map(of)).size > 1
  const list = byScore ? [...runs].sort((a, b) => (main(b).psnr ?? -1) - (main(a).psnr ?? -1)) : runs
  const search = runs.some((r) => searchRunName(r.name))
  const columns: { head: string; words?: boolean; cell: (r: TrainingRun) => string }[] = [
    ...(!search && differ((r) => r.config.depth) ? [{ head: 'Depth', cell: (r: TrainingRun) => fmtInt(r.config.depth as number) }] : []),
    ...(differ((r) => r.config.loss) ? [{ head: 'Loss', words: true, cell: (r: TrainingRun) => (r.config.loss ? lossName(String(r.config.loss)) : '—') }] : []),
    ...(differ((r) => r.config.iters) ? [{ head: 'Iterations', cell: (r: TrainingRun) => fmtInt(r.config.iters as number) }] : []),
    { head: 'PSNR, dB', cell: (r) => fmtNum(main(r).psnr, 2) },
    ...(runs.some((r) => isNum(gaussian(r)))
      ? [
          {
            head: 'Over Gaussian',
            cell: (r: TrainingRun) => {
              const [p, g] = [main(r).psnr, gaussian(r)]
              return isNum(p) && isNum(g) ? fmtSigned(p - g, 2) : '—'
            },
          },
        ]
      : []),
    { head: 'SSIM', cell: (r) => fmtNum(main(r).ssim, 3) },
    { head: 'Parameters', cell: (r) => fmtInt(r.params) },
    { head: 'Training time', cell: (r) => fmtSeconds(r.seconds) },
    ...(differ((r) => r.metrics_on)
      ? [{ head: 'Scored on', words: true, cell: (r: TrainingRun) => (r.metrics_on === 'select' ? 'part of the training sites' : 'validation sites') }]
      : []),
  ]
  return (
    <TableWrap tall label={byScore ? 'How the study’s network was chosen' : 'Other training runs'}>
      <table className="table">
        <thead>
          <tr>
            <th>Network</th>
            {columns.map((c) => (
              <th key={c.head} className={c.words ? undefined : 'num'}>
                {c.head}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {list.map((r) => (
            <tr key={r.file}>
              <RunCell run={r.name} name={searchRunName(r.name, false) ?? runName(r.name)} />
              {columns.map((c) => (
                <td key={c.head} className={c.words ? undefined : 'num'}>
                  {c.cell(r)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </TableWrap>
  )
}

/** The search made after the study: each way of training against the study's fill, one check a row and one line per
 *  training run in each cell. */
export function LaterSearch({ pm }: { pm: ProgramM }) {
  const cells = (list: MCell[] | undefined, digits = 2) =>
    list?.length ? (
      list.map((c) => (
        <span key={c.seed} className="seed-line">
          {mCellText({ ...c, verdict: null }, digits)}
          <em>
            {c.verdict}
            {c.after ? ' *' : ''}
          </em>
        </span>
      ))
    ) : (
      <span className="faint">not run</span>
    )
  const region = (c: MCandidate) => (c.winner ? [...(pm.loro?.seeds ?? []), ...(pm.loro?.later ?? [])] : [])
  const checks: { name: string; on: string; cell: (c: MCandidate) => ReactNode }[] = [
    { name: 'Drawn clouds', on: 'validation sites, dB', cell: (c) => cells(c.val) },
    { name: 'Real clouds', on: 'validation sites, dB', cell: (c) => cells(c.real) },
    { name: 'Radar switched off', on: 'validation sites, dB', cell: (c) => cells(c.radar) },
    { name: 'Regions never trained on', on: 'left out in turn, dB', cell: (c) => cells(region(c)) },
    { name: 'The land‑cover map', on: 'after its fill, mIoU', cell: (c) => cells(c.landcover, 3) },
  ]
  const all = pm.candidates.flatMap((c) => [...c.val, ...c.real, ...c.radar, ...(c.landcover ?? []), ...region(c)])
  const spread = regionSpread(pm)
  return (
    <div className="stack gap-16">
      <p className="note">{laterFillStory(pm)}</p>
      <TableWrap>
        <table className="table">
          <caption>Each new fill minus the study’s fill on the hidden pixels, with the 95% interval over sites or regions. One line per training run.</caption>
          <thead>
            <tr>
              <th>Check</th>
              {pm.candidates.map((c) => (
                <th key={c.id}>
                  {c.recipe}
                  <small>
                    {c.detail}
                    {c.detail && <br />}
                    {c.winner ? <b>chosen</b> : c.qualifies ? 'met the rule' : `turned down: ${whyTurnedDown(c.reasons)}`}
                  </small>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {checks.map((k) => (
              <tr key={k.name}>
                <th scope="row">
                  {k.name}
                  <small>{k.on}</small>
                </th>
                {pm.candidates.map((c) => (
                  <td key={c.id}>{k.cell(c)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </TableWrap>
      <p className="note">
        {spread && `${spread} `}
        {all.some((c) => c.verdict === 'negligible') && 'Negligible: there, but smaller than 0.1 dB. '}
        {all.some((c) => c.after) && '* Trained after the decision, to describe the result only.'}
      </p>
      {pm.errors.length + pm.missing.length > 0 && <p className="note">Not read: {[...pm.missing, ...pm.errors.map((e) => `${e.file} (${e.error})`)].join('; ')}.</p>}
    </div>
  )
}

/** Each saved classifier against each known change: one row per classifier, one column per site. */
export function StoryTable({ files }: { files: ResultsPayload['stories'] }) {
  const { results } = useData()
  const { sites, rows } = storyGrid(files)
  return (
    <TableWrap>
      <table className="table">
        <caption>Change in the class’s share, in percentage points. A classifier passes when its sign is the expected one.</caption>
        <thead>
          <tr>
            <th>Classifier</th>
            {sites.map((s) => (
              <th key={s.aoi}>
                {prettyAoi(s.aoi)}
                <small>
                  {s.class} should {s.expected_sign === 1 ? 'grow' : 'shrink'}, {s.first ? fmtDate(s.first) : '?'} to {s.last ? fmtDate(s.last) : '?'}
                </small>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          <tr>
            <th scope="row">Dynamic World</th>
            {sites.map((s) => (
              <td key={s.aoi}>{fmtPp(s.dw_delta)}</td>
            ))}
          </tr>
          {rows.map((r) => (
            <tr key={r.file}>
              <th scope="row">
                {capital(classifierName(results.data?.study?.classifiers, r.run) ?? r.run)}
                <small className="id">{idBreaks(r.run)}</small>
              </th>
              {r.cells.map((c, i) => (
                <td key={sites[i].aoi}>
                  {c ? (
                    <>
                      {fmtPp(c.clf_delta)}
                      <small>
                        {c.pass ? 'right way' : <b>wrong way</b>}
                        {c.held_out ? ', site never seen' : ', trained on this site'}
                      </small>
                    </>
                  ) : (
                    '—'
                  )}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </TableWrap>
  )
}

