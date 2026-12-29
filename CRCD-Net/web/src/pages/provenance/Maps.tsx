// The five maps of the whole period, and what the picture on show means: one sentence and its levels with their shares.
import type { ProvFrameImage, ProvMapId, ProvenanceResult } from '../../lib/api'
import { fmtDate, fmtNum, fmtPct } from '../../lib/format'
import { legendShares } from '../../lib/provenance'
import { KINDS } from './Timeline'

export const MAPS: { id: ProvMapId; label: string; what: string }[] = [
  {
    id: 'priority',
    label: 'Priority',
    what: 'Where the rules would look first. A fixed sum: kind of change 0.30, persistence 0.25, size of the signal change 0.20, confidence 0.15, area 0.10.',
  },
  {
    id: 'transition',
    label: 'Kind of change',
    what: 'What each pixel became between the first and the last date.',
  },
  {
    id: 'persistence',
    label: 'Persistence',
    what: 'How steadily a change held, for every pixel that changed at any date.',
  },
  {
    id: 'evidence',
    label: 'Evidence',
    what: 'Which signal moved where the class changed: radar, optical, both, or neither by much.',
  },
  {
    id: 'confidence',
    label: 'Confidence',
    what: 'A fixed sum, not a probability: classifier margin 0.35, persistence 0.30, sensor agreement 0.20, size of the signal change 0.15.',
  },
]

/** The levels a map really draws here, for the key in its corner. */
export function levelsOnMap(r: ProvenanceResult, map: ProvMapId): { label: string; color: string }[] {
  return named(r, map).filter((x) => x.fraction)
}

const named = (r: ProvenanceResult, map: ProvMapId) =>
  legendShares(r.legends[map], r.map_shares[map]).map((x) => ({ ...x, label: x.label.replace('SAR', 'Radar') }))

interface Level {
  id: string
  label: string
  color?: string
  fraction: number | null
}

function Levels({ head, rows }: { head: string; rows: Level[] }) {
  return (
    <table className="tally">
      <thead>
        <tr>
          <th scope="col">{head}</th>
          <th scope="col">Share of the site</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((x) => (
          <tr key={x.id}>
            <th scope="row">
              <span className="series">
                <i className="swatch" style={{ background: x.color }} aria-hidden />
                {x.label}
              </span>
            </th>
            <td>{x.fraction === null ? '—' : x.fraction === 0 ? '0%' : x.fraction < 0.0005 ? '<0.1%' : fmtPct(x.fraction, 1)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export function MapReading({ r, map }: { r: ProvenanceResult; map: ProvMapId }) {
  const def = MAPS.find((x) => x.id === map)!
  return (
    <section className="reading" aria-labelledby="pv-reading">
      <h3 id="pv-reading">{def.label}</h3>
      <p>{def.what}</p>
      <Levels head="Level" rows={named(r, map)} />
    </section>
  )
}

export function DateReading({ r, kind, at, colors }: { r: ProvenanceResult | null; kind: ProvFrameImage; at: number; colors: { name: string; color: string }[] }) {
  const def = KINDS.find((x) => x.id === kind)!
  const f = r?.frames[at]
  return (
    <section className="reading" aria-labelledby="pv-reading">
      <h3 id="pv-reading">
        {def.label}
        {f && `, ${fmtDate(f.date)}`}
      </h3>
      <p>
        {def.what}
        {f && kind === 'w_sar' && ` Mean weights on this date: radar ${fmtNum(f.w_sar_mean, 2)}, optical ${fmtNum(f.w_opt_mean, 2)}.`}
      </p>
      {f && kind === 'landcover' && (
        <Levels
          head="Class"
          rows={r!.classes.map((c, i) => ({ id: c, label: c, color: colors.find((x) => x.name === c)?.color, fraction: f.class_fractions[i] }))}
        />
      )}
    </section>
  )
}
