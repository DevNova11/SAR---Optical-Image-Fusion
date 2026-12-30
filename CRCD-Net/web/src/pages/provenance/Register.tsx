// The hotspots as a table: filter by kind of change, save for a spreadsheet or a GIS, pick a row to read it beside the table.
import { Download } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Chip } from '../../components/ui'
import type { Hotspot, ProvBarId, ProvenanceResult } from '../../lib/api'
import { fmtDate, fmtPct } from '../../lib/format'
import { filterHotspots, fmtHa, hotspotsCsv, nameOf, secondOpinion } from '../../lib/provenance'
import { download, Level } from './common'

const FIRST = 40
const MORE = 200

export function Register({ r, bar, picked, onPick }: { r: ProvenanceResult; bar: ProvBarId; picked: Hotspot; onPick: (h: Hotspot) => void }) {
  const b = r.bars[bar]
  const [kinds, setKinds] = useState<Set<string>>(new Set())
  const [shown, setShown] = useState(FIRST)
  const counts = useMemo(() => new Map(r.legends.kind.map((k) => [k.id, b.hotspots.filter((h) => h.kind === k.id).length])), [r, b])
  const wanted = useMemo(() => new Set([...kinds].filter((k) => counts.get(k))), [kinds, counts]) // a kind another setting does not show
  const rows = useMemo(() => filterHotspots(b.hotspots, wanted), [b, wanted])
  const opinions = b.hotspots.some((h) => h.dw)
  const toggle = (k: string) => {
    setShown(FIRST)
    setKinds((s) => {
      const n = new Set(s)
      if (!n.delete(k)) n.add(k)
      return n
    })
  }
  // a hotspot picked on the map: bring its row into the table's window, without moving the page
  const win = useRef<HTMLDivElement>(null)
  const at = rows.indexOf(picked)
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

  const { aoi, dates } = r.settings
  const files = `/api/web/provenance/${r.key}`
  const present = r.legends.kind.filter((k) => counts.get(k.id))
  return (
    <div className="stack gap-12">
      <div className="reg-tools">
        {present.length > 1 && (
          <div className="reg-filter" role="group" aria-label="Show only these kinds of change">
            {present.map((k) => (
              <Chip key={k.id} pressed={wanted.has(k.id)} onClick={() => toggle(k.id)}>
                <Level id={k.id} legend={r.legends.kind} /> <span className="num">{counts.get(k.id)}</span>
              </Chip>
            ))}
          </div>
        )}
        <div className="reg-save" role="group" aria-label="Save">
          <button
            type="button"
            className="btn small"
            title="The hotspots listed here, for a spreadsheet"
            onClick={() => download(`crcd_hotspots_${bar}_${aoi}_${dates[0]}_${dates[dates.length - 1]}.csv`, hotspotsCsv(rows, { aoi, dates, from: b.from }), 'text/csv')}
          >
            <Download size={15} strokeWidth={2.2} aria-hidden /> CSV
          </button>
          {r.files.geojson && (
            <a className="btn small" href={`${files}/hotspots_${bar}.geojson`} download title="The outlines of all hotspots, for a GIS">
              <Download size={15} strokeWidth={2.2} aria-hidden /> GeoJSON
            </a>
          )}
          {r.files.geotiff && (
            <a className="btn small" href={`${files}/change.tif`} download title="Likelihood, classes and first date of every pixel, for a GIS">
              <Download size={15} strokeWidth={2.2} aria-hidden /> GeoTIFF
            </a>
          )}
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
              {opinions && <th className="spare">Dynamic World</th>}
              <th className="num">Likelihood</th>
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, shown).map((h) => (
              <tr key={h.rank} className="opens" aria-current={h === picked} onClick={() => onPick(h)}>
                <td className="num">{h.rank}</td>
                <td>
                  <button type="button" className="link" onClick={() => onPick(h)}>
                    <Level id={h.kind} legend={r.legends.kind} name={nameOf(h)} />
                  </button>
                  <small className="narrow">seen from {fmtDate(h.first_seen)}</small>
                </td>
                <td className="num">{fmtHa(h.area_hectares)}</td>
                <td className="nowrap wide">{fmtDate(h.first_seen)}</td>
                {opinions && <td className="nowrap spare">{secondOpinion(h)?.word ?? '—'}</td>}
                <td className="num">{fmtPct(h.likelihood, 0)}</td>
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
      {b.hotspots.length < b.hotspots_total && (
        <p className="note">
          The first {b.hotspots.length} of {b.hotspots_total} hotspots are listed.
        </p>
      )}
    </div>
  )
}
