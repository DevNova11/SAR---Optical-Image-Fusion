// The hotspot register: filter by rule-based priority, export CSV or JSON, open a row in the detail view.
import { Download } from 'lucide-react'
import { useMemo, useState } from 'react'
import type { ProvenanceResult } from '../../lib/api'
import { fmtNum } from '../../lib/format'
import { PRIORITY_ORDER, filterHotspots, fmtHa, hotspotsCsv } from '../../lib/provenance'
import { PriorityLabel, download } from './common'

// The first page is short so the register does not bury the page; "Show more" opens the rest in large steps.
const FIRST = 20
const MORE = 200

export function Register({ r, onOpen }: { r: ProvenanceResult; onOpen: (id: string) => void }) {
  const [levels, setLevels] = useState<Set<string>>(new Set())
  const [shown, setShown] = useState(FIRST)
  const rows = useMemo(() => filterHotspots(r.hotspots, levels), [r.hotspots, levels])
  const counts = useMemo(() => {
    const c: Record<string, number> = {}
    for (const h of r.hotspots) c[h.priority_level] = (c[h.priority_level] ?? 0) + 1
    return c
  }, [r.hotspots])
  const toggle = (l: string) =>
    setLevels((s) => {
      const n = new Set(s)
      if (n.has(l)) n.delete(l)
      else n.add(l)
      return n
    })
  const base = `provenance_${r.settings.aoi}_${r.settings.dates[0]}_${r.settings.dates[r.settings.dates.length - 1]}`
  return (
    <div className="stack gap-12">
      <div className="reg-tools">
        <div className="row gap-8 wrap" role="group" aria-label="Filter by rule-based priority">
          {PRIORITY_ORDER.map((l) => (
            <button key={l} type="button" className="chip" aria-pressed={levels.has(l)} disabled={!counts[l]} onClick={() => toggle(l)}>
              <PriorityLabel level={l} legend={r.legends.priority} /> <span className="num faint">{counts[l] ?? 0}</span>
            </button>
          ))}
        </div>
        <div className="row gap-8" role="group" aria-label="Export the listed hotspots">
          <button
            type="button"
            className="btn small"
            onClick={() => download(`${base}.csv`, hotspotsCsv(rows, { aoi: r.settings.aoi, dates: r.settings.dates }), 'text/csv')}
          >
            <Download size={15} strokeWidth={2} aria-hidden /> CSV
          </button>
          <button
            type="button"
            className="btn small"
            onClick={() =>
              download(
                `${base}.json`,
                JSON.stringify({ note: r.disclaimer, settings: r.settings, engine: r.engine, hotspots: rows }, null, 2),
                'application/json',
              )
            }
          >
            <Download size={15} strokeWidth={2} aria-hidden /> JSON
          </button>
        </div>
      </div>
      <p className="xs faint">
        {r.hotspots.length < r.hotspots_total ? `The top ${r.hotspots.length} of ${r.hotspots_total} hotspots by rank are listed. ` : ''}
        Pick a row to open its detail.
      </p>
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th className="num">Rank</th>
              <th>Priority</th>
              <th>Change</th>
              <th className="num">Area</th>
              <th>First seen</th>
              <th>Persistence</th>
              <th>Sensor evidence</th>
              <th className="num">Confidence</th>
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, shown).map((h) => (
              <tr
                key={h.hotspot_id}
                className="clickable"
                tabIndex={0}
                onClick={() => onOpen(h.hotspot_id)}
                onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), onOpen(h.hotspot_id))}
                aria-label={`Open hotspot ${h.hotspot_id}`}
              >
                <td className="num">{h.rank}</td>
                <td>
                  <PriorityLabel level={h.priority_level} legend={r.legends.priority} />
                </td>
                <td className="nowrap">
                  {h.previous_class} → {h.current_class}
                </td>
                <td className="num">{fmtHa(h.area_hectares)}</td>
                <td className="num left">{h.first_detected}</td>
                <td>{h.persistence_level}</td>
                <td>{r.legends.evidence.find((e) => e.id === h.sensor_attribution)?.label ?? h.sensor_attribution}</td>
                <td className="num">{fmtNum(h.confidence, 2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.length > shown && (
        <button type="button" className="btn small" style={{ alignSelf: 'flex-start' }} onClick={() => setShown((s) => s + MORE)}>
          Show more ({rows.length - shown} left)
        </button>
      )}
      {!rows.length && <p className="small muted">No hotspot at these priority levels.</p>}
    </div>
  )
}
