// One hotspot up close: before and after, the scores behind its priority, and its centre pixel on each date.
import type { Hotspot, ProvenanceResult } from '../../lib/api'
import { fmtDate, fmtInt, fmtNum } from '../../lib/format'
import { cropAround, describeHotspot } from '../../lib/provenance'
import { PriorityLabel } from './common'

function Crop({ images, h, shape, caption, alt }: { images: string[]; h: Hotspot; shape: [number, number]; caption: string; alt: string }) {
  const c = cropAround(h.bounding_box, shape)
  return (
    <figure className="tile">
      <div
        className="tile-img crop"
        role="img"
        aria-label={alt}
        style={{
          backgroundImage: images.map((u) => `url("${u}")`).join(', '),
          backgroundSize: images.map(() => c.bgSize).join(', '),
          backgroundPosition: images.map(() => c.bgPosition).join(', '),
        }}
      >
        <span className="crop-box" style={c.box} />
      </div>
      <figcaption>{caption}</figcaption>
    </figure>
  )
}

const SCORES: { key: 'priority_score' | 'confidence' | 'persistence_score' | 'change_magnitude' | 'sar_evidence' | 'optical_evidence' | 'sensor_agreement'; label: string }[] = [
  { key: 'priority_score', label: 'Priority' },
  { key: 'confidence', label: 'Confidence' },
  { key: 'persistence_score', label: 'Persistence' },
  { key: 'change_magnitude', label: 'Size of the signal change' },
  { key: 'sar_evidence', label: 'Radar evidence' },
  { key: 'optical_evidence', label: 'Optical evidence' },
  { key: 'sensor_agreement', label: 'Sensor agreement' },
]

export function Drill({ r, h, colors }: { r: ProvenanceResult; h: Hotspot; colors: { name: string; color: string }[] }) {
  const first = r.frames[0]
  const last = r.frames[r.frames.length - 1]
  const t = h.trajectory
  const differs = t.length > 0 && (t[0] !== h.previous_class || t[t.length - 1] !== h.current_class)
  return (
    <article className="hot" aria-labelledby="hot-title" aria-live="polite">
      <header>
        <h3 id="hot-title">
          {h.previous_class} to {h.current_class.toLowerCase()}, rank {h.rank}
        </h3>
        <PriorityLabel level={h.priority_level} legend={r.legends.priority} />
      </header>
      <div className="crops">
        <Crop images={[first.images.optical]} h={h} shape={r.shape} caption={fmtDate(first.date)} alt={`The hotspot on ${fmtDate(first.date)}`} />
        <Crop images={[last.images.optical]} h={h} shape={r.shape} caption={fmtDate(last.date)} alt={`The hotspot on ${fmtDate(last.date)}`} />
        <Crop images={[r.maps.priority, last.images.optical]} h={h} shape={r.shape} caption="Flagged pixels" alt="The flagged pixels over the last date" />
      </div>
      <p>{describeHotspot(h)}</p>
      <table className="scores">
        <caption>Scores from fixed rules, 0 to 1. None is a probability.</caption>
        <tbody>
          {SCORES.map((s) => (
            <tr key={s.key}>
              <th scope="row">{s.label}</th>
              <td className="bar" aria-hidden>
                <i style={{ width: `${Math.max(0, Math.min(1, h[s.key])) * 100}%` }} />
              </td>
              <td>{fmtNum(h[s.key], 2)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <div>
        <h4>Its centre pixel on each date</h4>
        <ol className="traj">
          {t.map((c, k) => (
            <li key={k}>
              <span className="series">
                <i className="swatch" style={{ background: colors.find((x) => x.name === c)?.color }} aria-hidden />
                {c}
              </span>
              <small>{r.settings.dates[k] ? fmtDate(r.settings.dates[k]) : `Date ${k + 1}`}</small>
            </li>
          ))}
        </ol>
        {differs && <p className="note">One pixel can differ from the hotspot’s majority, and here it does: trust the map over this row.</p>}
      </div>
      <p className="note">
        <span className="id">{h.hotspot_id}</span>, {fmtInt(h.area_pixels)} pixels of {r.pixel_size_m} m, centre at row {h.centroid_rc[0]}, column{' '}
        {h.centroid_rc[1]}.
      </p>
    </article>
  )
}
