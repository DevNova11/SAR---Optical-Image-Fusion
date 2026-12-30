// The three maps of the whole period, and what the picture on show means: one sentence and its levels with their shares.
import type { ProvBarId, ProvFrameImage, ProvMapId, ProvenanceResult } from '../../lib/api'
import { fmtDate, fmtPct } from '../../lib/format'
import { legendShares } from '../../lib/provenance'
import { KINDS } from './Timeline'

export const MAPS: { id: ProvMapId; label: string; what: string }[] = [
  { id: 'likelihood', label: 'Likelihood', what: 'How likely it is that Dynamic World’s maps changed here too between the first date and the last.' },
  { id: 'kind', label: 'Kind of change', what: 'Named after the class a place had before and the one it has now.' },
  { id: 'since', label: 'Since when', what: 'The first date that shows the new class. The change came some time after the date before it.' },
]

const DAY = /^\d{4}-\d{2}-\d{2}$/

/** The levels of a map with their share of the site; a date as one reads it. */
const named = (r: ProvenanceResult, bar: ProvBarId, map: ProvMapId) =>
  legendShares(r.legends[map], r.bars[bar].map_shares[map]).map((x) => ({ ...x, label: DAY.test(x.label) ? fmtDate(x.label) : x.label }))

/** The key lies on the map, so its names are short; the table beside it has them in full. */
const SHORT: Record<string, string> = { veg_loss: 'Vegetation loss', water: 'Water change', regrowth: 'Regrowth', swap: 'Farm–forest swap', other: 'Other change' }

/** The levels a map really draws here, for the key in its corner. */
export function levelsOnMap(r: ProvenanceResult, bar: ProvBarId, map: ProvMapId): { label: string; color: string }[] {
  return named(r, bar, map)
    .filter((x) => x.fraction)
    .map((x) => ({ ...x, label: SHORT[x.id] ?? x.label }))
}

function Levels({ head, rows }: { head: string; rows: { id: string; label: string; color?: string; fraction: number | null }[] }) {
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

const HEADS: Record<ProvMapId, string> = { likelihood: 'Likelihood', kind: 'Kind', since: 'First seen' }

/** `unmeasured`: the likelihood was fitted and checked with other networks than the ones that read this site. */
export function MapReading({ r, bar, map, unmeasured }: { r: ProvenanceResult; bar: ProvBarId; map: ProvMapId; unmeasured?: boolean }) {
  const def = MAPS.find((x) => x.id === map)!
  // likelihoods under the chosen setting are not on this map at all
  const rows = named(r, bar, map).filter((x) => map !== 'likelihood' || Number(x.id) >= Math.round(100 * r.bars[bar].from))
  return (
    <section className="reading" aria-labelledby="pv-reading">
      <h3 id="pv-reading">{def.label}</h3>
      <p>
        {def.what}
        {map === 'likelihood' && unmeasured && ' It was fitted and checked with other networks than the ones on this computer: here it ranks places, and its percentages may be off.'}
      </p>
      <Levels head={HEADS[map]} rows={rows} />
    </section>
  )
}

export function DateReading({ r, kind, at, colors }: { r: ProvenanceResult; kind: ProvFrameImage; at: number; colors: { name: string; color: string }[] }) {
  const def = KINDS.find((x) => x.id === kind)!
  const f = r.frames[at]
  return (
    <section className="reading" aria-labelledby="pv-reading">
      <h3 id="pv-reading">
        {def.label}, {fmtDate(f.date)}
      </h3>
      <p>{def.what}</p>
      {kind === 'landcover' && (
        <Levels head="Class" rows={r.classes.map((c, i) => ({ id: c, label: c, color: colors.find((x) => x.name === c)?.color, fraction: f.class_fractions[i] }))} />
      )}
    </section>
  )
}
