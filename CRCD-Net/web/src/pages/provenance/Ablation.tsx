// The seven-stage ablation, rerun on this screening: what each piece adds to the share of the site flagged.
import { useState } from 'react'
import { ErrorNote, Spinner } from '../../components/ui'
import { api, type AblationStage, type ProvenanceResult } from '../../lib/api'
import { useAsync } from '../../lib/data'
import { fmtDate, fmtInt, fmtNum, fmtPct, isNum } from '../../lib/format'

const DAY = /\d{4}-\d{2}-\d{2}/g
const extra = (e: AblationStage['extra'][number]) =>
  e.value === null ? '—' : typeof e.value === 'string' ? e.value : e.kind === 'pct' ? fmtPct(e.value, 1) : Number.isInteger(e.value) ? fmtInt(e.value) : fmtNum(e.value, 2)

export function Ablation({ r }: { r: ProvenanceResult }) {
  const [asked, setAsked] = useState(false)
  const a = useAsync(asked ? (s) => api.ablation({ aoi: r.settings.aoi, dates: r.settings.dates }, s) : null, [r.key, asked], `ablation|${r.key}`)
  const x = a.data
  const top = x ? Math.max(0.0001, ...x.stages.map((s) => s.changed_fraction ?? 0)) : 1
  return (
    <div className="stack gap-16">
      <p className="note">
        Seven stages, each adding one piece. Stages 1 to 5 compare {fmtDate(r.settings.dates[0])} with{' '}
        {fmtDate(r.settings.dates[r.settings.dates.length - 1])}; 6 and 7 come from the screening above.
      </p>
      {a.error ? (
        <ErrorNote error={a.error} onRetry={a.reload} />
      ) : a.loading ? (
        <Spinner label="Running the stages" />
      ) : !x ? (
        <div>
          <button type="button" className="btn" onClick={() => setAsked(true)}>
            Run the seven stages
          </button>
        </div>
      ) : (
        <>
          <div className="table-wrap">
            <table className="table stages">
              <thead>
                <tr>
                  <th className="num">Stage</th>
                  <th>What it adds</th>
                  <th className="num">Dates</th>
                  <th colSpan={2}>Share of the site flagged</th>
                  <th className="num">Area</th>
                  <th>Also measured</th>
                </tr>
              </thead>
              <tbody>
                {x.stages.map((s) => (
                  <tr key={s.id}>
                    <td className="num">{s.stage}</td>
                    <th scope="row">
                      {s.name}
                      <small>{s.what}</small>
                    </th>
                    <td className="num">{s.dates}</td>
                    <td className="bar" aria-hidden>
                      {isNum(s.changed_fraction) && <i style={{ width: `${(100 * s.changed_fraction) / top}%` }} />}
                    </td>
                    <td className="num">
                      {isNum(s.changed_fraction) ? fmtPct(s.changed_fraction, 1) : '—'}
                      {s.id === 'persistence' && <small>lasting</small>}
                    </td>
                    <td className="num">{isNum(s.changed_area_km2) ? `${fmtNum(s.changed_area_km2, 2)} km²` : '—'}</td>
                    <td>{s.extra.length ? s.extra.map((e) => <div key={e.label}>{`${e.label.replace(DAY, (d) => fmtDate(d))}: ${extra(e)}`}</div>) : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="note">{x.disclaimer}</p>
        </>
      )}
    </div>
  )
}
