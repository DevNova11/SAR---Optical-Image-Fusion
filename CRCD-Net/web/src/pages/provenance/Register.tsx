// The hotspot register: filter by rule-based priority, save as CSV or JSON, pick a row to read it beside the table.
import { Download } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Chip } from '../../components/ui'
import type { ProvenanceResult } from '../../lib/api'
import { fmtDate, fmtNum } from '../../lib/format'
import { filterHotspots, fmtHa, hotspotsCsv, PRIORITY_ORDER } from '../../lib/provenance'
import { download, PriorityLabel } from './common'

const FIRST = 40
const MORE = 200

export function Register({ r, picked, onPick }: { r: ProvenanceResult; picked: string; onPick: (id: string) => void }) {
  const [levels, setLevels] = useState<Set<string>>(new Set())
  const [shown, setShown] = useState(FIRST)
  const rows = useMemo(() => filterHotspots(r.hotspots, levels), [r.hotspots, levels])
  const counts = useMemo(() => {
    const c: Record<string, number> = {}
    for (const h of r.hotspots) c[h.priority_level] = (c[h.priority_level] ?? 0) + 1
    return c
  }, [r.hotspots])
  const toggle = (l: string) => {
    setShown(FIRST)
    setLevels((s) => {
      const n = new Set(s)
      if (!n.delete(l)) n.add(l)
      return n
    })
  }
  // a hotspot picked on the map: bring its row into the table's window, without moving the page
  const win = useRef<HTMLDivElement>(null)
  const at = rows.findIndex((h) => h.hotspot_id === picked)
  useEffect(() => {
    if (at >= shown) setShown(at + 1)
  }, [at, shown])
  useEffect(() => {
    const box = win.current
    const row = box?.querySelector<HTMLElement>('tr[aria-current="true"]')
    if (!box || !row) return
    const top = row.offsetTop - 48
    if (top < box.scrollTop || row.offsetTop + row.offsetHeight > box.scrollTop + box.clientHeight) box.scrollTop = Math.max(0, top - 60)
  }, [picked, shown])

  const base = `provenance_${r.settings.aoi}_${r.settings.dates[0]}_${r.settings.dates[r.settings.dates.length - 1]}`
  return (
    <div className="stack gap-12">
      <div className="reg-tools">
        <div className="reg-filter" role="group" aria-label="Show only these priorities">
          {PRIORITY_ORDER.map((l) => (
            <Chip key={l} pressed={levels.has(l)} disabled={!counts[l]} onClick={() => toggle(l)}>
              <PriorityLabel level={l} legend={r.legends.priority} /> <span className="num">{counts[l] ?? 0}</span>
            </Chip>
          ))}
        </div>
        <div className="reg-save" role="group" aria-label="Save the listed hotspots">
          <button
            type="button"
            className="btn small"
            onClick={() => download(`${base}.csv`, hotspotsCsv(rows, { aoi: r.settings.aoi, dates: r.settings.dates }), 'text/csv')}
          >
            <Download size={15} strokeWidth={2.2} aria-hidden /> CSV
          </button>
          <button
            type="button"
            className="btn small"
            onClick={() =>
              download(`${base}.json`, JSON.stringify({ note: r.disclaimer, settings: r.settings, engine: r.engine, hotspots: rows }, null, 2), 'application/json')
            }
          >
            <Download size={15} strokeWidth={2.2} aria-hidden /> JSON
          </button>
        </div>
      </div>
      <div className="table-wrap tall fits" ref={win}>
        <table className="table">
          <thead>
            <tr>
              <th className="num">Rank</th>
              <th>Change</th>
              <th className="num">Area</th>
              <th className="wide">First seen</th>
              <th className="spare">Persistence</th>
              <th className="spare">Evidence</th>
              <th className="num wide">Confidence</th>
              <th>Priority</th>
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, shown).map((h) => (
              <tr key={h.hotspot_id} className="opens" aria-current={h.hotspot_id === picked} onClick={() => onPick(h.hotspot_id)}>
                <td className="num">{h.rank}</td>
                <td>
                  <button type="button" className="link" onClick={() => onPick(h.hotspot_id)}>
                    {h.previous_class} to {h.current_class.toLowerCase()}
                  </button>
                  <small className="narrow">since {fmtDate(h.first_detected)}</small>
                </td>
                <td className="num">{fmtHa(h.area_hectares)}</td>
                <td className="nowrap wide">{fmtDate(h.first_detected)}</td>
                <td className="spare">{h.persistence_level}</td>
                <td className="spare">{(r.legends.evidence.find((e) => e.id === h.sensor_attribution)?.label ?? h.sensor_attribution).replace('SAR', 'Radar')}</td>
                <td className="num wide">{fmtNum(h.confidence, 2)}</td>
                <td>
                  <PriorityLabel level={h.priority_level} legend={r.legends.priority} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length > shown && (
          <button type="button" className="btn small reg-more" onClick={() => setShown((s) => s + MORE)}>
            Show more ({rows.length - shown} left)
          </button>
        )}
      </div>
      {r.hotspots.length < r.hotspots_total && (
        <p className="note">
          The top {r.hotspots.length} of {r.hotspots_total} hotspots by rank are listed.
        </p>
      )}
    </div>
  )
}
