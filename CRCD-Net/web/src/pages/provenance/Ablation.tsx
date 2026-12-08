// The August 7-stage ablation, rerun on this screening: what each piece adds to the share of the site flagged.
import { Layers } from 'lucide-react'
import { useState } from 'react'
import { Disclosure, ErrorNote, Spinner } from '../../components/ui'
import { api, type AblationStage, type ProvenanceResult } from '../../lib/api'
import { useAsync } from '../../lib/data'
import { fmtDate, fmtInt, fmtNum, fmtPct, isNum } from '../../lib/format'

const extra = (e: AblationStage['extra'][number]) =>
  e.value === null
    ? '—'
    : typeof e.value === 'string'
      ? e.value
      : e.kind === 'pct'
        ? fmtPct(e.value, 1)
        : Number.isInteger(e.value)
          ? fmtInt(e.value)
          : fmtNum(e.value, 2)

export function Ablation({ r }: { r: ProvenanceResult }) {
  const [asked, setAsked] = useState(false)
  const a = useAsync(asked ? (s) => api.ablation({ aoi: r.settings.aoi, dates: r.settings.dates }, s) : null, [r.key, asked])
  const x = a.data
  const first = r.settings.dates[0]
  const last = r.settings.dates[r.settings.dates.length - 1]
  const top = x ? Math.max(0.0001, ...x.stages.map((s) => s.changed_fraction ?? 0)) : 1
  return (
    <div className="stack gap-16">
      <div className="stack gap-8">
        <h3 className="title-s">What each piece adds: the 7‑stage ablation</h3>
        <p className="prov-prose muted">
          Seven stages, each adding one piece: optical alone, radar alone, a fixed blend, a reliability‑weighted blend, land‑cover classes,
          persistence across all {r.settings.dates.length} dates, then the full rule‑based system. Stages 1 to 5 compare {fmtDate(first)}{' '}
          with {fmtDate(last)}; 6 and 7 come from the screening above.
        </p>
      </div>
      {!asked && (
        <div className="row gap-12 wrap">
          <button type="button" className="btn" onClick={() => setAsked(true)}>
            <Layers size={18} aria-hidden /> Run the ablation
          </button>
          <span className="small muted">Reuses this screening; the four quick stages take a few seconds.</span>
        </div>
      )}
      {a.loading && <Spinner label="Running the quick stages…" />}
      <ErrorNote error={a.error} onRetry={a.reload} />
      {x && (
        <>
          <div className="table-wrap">
            <table className="table abl-table">
              <thead>
                <tr>
                  <th className="num">Stage</th>
                  <th>What it adds</th>
                  <th className="num">Dates</th>
                  <th>Share of the site flagged</th>
                  <th className="num">Area</th>
                  <th>Also measured</th>
                </tr>
              </thead>
              <tbody>
                {x.stages.map((s) => (
                  <tr key={s.id}>
                    <td className="num">{s.stage}</td>
                    <td>
                      <b>{s.name}</b>
                      <div className="prov-cell-note muted">{s.what}</div>
                    </td>
                    <td className="num">{s.dates}</td>
                    <td>
                      {s.changed_fraction === null ? (
                        '—'
                      ) : (
                        <div className="abl-share">
                          <span className="abl-bar" aria-hidden>
                            <i style={{ width: `${(100 * s.changed_fraction) / top}%` }} />
                          </span>
                          <span className="num">{fmtPct(s.changed_fraction, 1)}</span>
                          {s.id === 'persistence' && <span className="prov-cell-note muted">lasting</span>}
                        </div>
                      )}
                    </td>
                    <td className="num">{isNum(s.changed_area_km2) ? `${fmtNum(s.changed_area_km2, 3)} km²` : '—'}</td>
                    <td className="prov-cell-note">
                      {s.extra.length === 0
                        ? '—'
                        : s.extra.map((e) => (
                            <div key={e.label}>
                              {e.label}: <span className="num">{extra(e)}</span>
                            </div>
                          ))}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="prov-prose muted">{x.disclaimer}</p>
          <Disclosure summary="How these rows differ from August">
            <p className="prov-prose muted">
              Stages 1 and 2 use Otsu's threshold like stage 3 (August flagged the top 15% of differences, so both always read 15%), stage 4
              now reports a share, and every share counts only pixels valid at both dates. August's prose verdicts are left out.
            </p>
          </Disclosure>
          <p className="xs faint">
            {x.cached ? 'Read from the cache' : `Quick stages ran in ${fmtNum(x.elapsed, 1)} s`} · key{' '}
            <span className="prov-code">{x.key}</span>
          </p>
        </>
      )}
    </div>
  )
}
