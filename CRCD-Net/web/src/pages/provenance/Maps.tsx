// The five provenance maps (transition, persistence, sensor evidence, confidence, priority), one at a time over the
// greyed last optical date, with each level's share of the site printed beside its swatch.
import { useState } from 'react'
import { Segmented } from '../../components/ui'
import type { ProvMapId, ProvenanceResult } from '../../lib/api'
import { fmtPct } from '../../lib/format'
import { legendShares } from '../../lib/provenance'
import { ScreenImg } from './common'

const MAPS: { id: ProvMapId; label: string; what: string }[] = [
  {
    id: 'transition',
    label: 'Transition',
    what: 'What each pixel became between the first and the last date, grouped. “Changed, then changed back” marks pixels that left their class at a middle date and returned.',
  },
  {
    id: 'persistence',
    label: 'Persistence',
    what: 'How steadily a change held: when it began, then the share of later dates in the final class. Drawn over every pixel that changed at any date.',
  },
  {
    id: 'evidence',
    label: 'Sensor evidence',
    what: 'Where the class changed, which signal moved: radar backscatter, optical reflectance, both, or neither by much.',
  },
  {
    id: 'confidence',
    label: 'Confidence',
    what: 'A fixed weighted sum: classifier margin 0.35, persistence 0.30, sensor agreement 0.20, change size 0.15. A score, not a probability.',
  },
  {
    id: 'priority',
    label: 'Priority',
    what: 'A fixed weighted sum: transition severity 0.30, persistence 0.25, change size 0.20, confidence 0.15, area 0.10, cut into four levels.',
  },
]

export function Maps({ r }: { r: ProvenanceResult }) {
  const [m, setM] = useState<ProvMapId>('priority')
  const def = MAPS.find((x) => x.id === m)!
  const last = r.frames[r.frames.length - 1]
  const first = r.frames[0]
  const rows = legendShares(r.legends[m], r.map_shares[m])
  const max = Math.max(1e-9, ...rows.map((x) => x.fraction ?? 0))
  return (
    <div className="stack gap-20">
      <Segmented label="Map" value={m} onChange={setM} options={MAPS.map((x) => ({ value: x.id, label: x.label }))} />
      <div className="prov-map">
        <figure className="figure">
          <div className="screen">
            <ScreenImg className="under" src={last.images.optical} alt={`Optical image, ${last.date}`} />
            <ScreenImg className="over" src={r.maps[m]} alt={`${def.label} map over the last date`} />
          </div>
          <figcaption>
            {def.label} over the optical image of <span className="num">{last.date}</span>, greyed. Pixels with nothing to show are left
            clear.
          </figcaption>
        </figure>
        <div className="stack gap-16">
          <div className="stack gap-8">
            <h3 className="title-s">{def.label}</h3>
            <p className="prov-prose muted">{def.what}</p>
          </div>
          <div className="levels" role="list" aria-label={`${def.label} levels, share of the site`}>
            {rows.map((x) => (
              <div className="level-row" role="listitem" key={x.id}>
                <i className="swatch" style={{ background: x.color }} aria-hidden />
                <span>{x.label}</span>
                <span className="v">{x.fraction === null ? '—' : fmtPct(x.fraction, 1)}</span>
                <span className="bar" aria-hidden>
                  <i style={{ width: `${((x.fraction ?? 0) / max) * 100}%`, background: x.color }} />
                </span>
              </div>
            ))}
          </div>
          <p className="xs faint">Share of the whole site, counted over the pixels this map draws.</p>
        </div>
      </div>
      <div className="grid cols-2">
        {[first, last].map((fr, k) => (
          <figure className="figure" key={fr.date}>
            <figcaption>
              <b>{k === 0 ? 'First date' : 'Last date'}</b> · land cover, rule classifier · <span className="num">{fr.date}</span>
            </figcaption>
            <div className="screen">
              <ScreenImg src={fr.images.landcover} alt={`Rule land cover, ${fr.date}`} />
            </div>
          </figure>
        ))}
      </div>
    </div>
  )
}
