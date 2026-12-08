// One hotspot up close: crops before and after, the rule scores behind its priority, and its centre pixel's trajectory.
import type { Hotspot, ProvenanceResult } from '../../lib/api'
import { useData } from '../../lib/data'
import { fmtInt, fmtNum } from '../../lib/format'
import { cropAround, describeHotspot, fmtHa } from '../../lib/provenance'
import { OPT_COLOR, SAR_COLOR } from './common'

function Crop({ images, bbox, shape, label }: { images: string[]; bbox: Hotspot['bounding_box']; shape: [number, number]; label: string }) {
  const c = cropAround(bbox, shape)
  return (
    <figure className="figure">
      <div
        className="crop"
        role="img"
        aria-label={label}
        style={{
          backgroundImage: images.map((u) => `url("${u}")`).join(', '),
          backgroundSize: images.map(() => c.bgSize).join(', '),
          backgroundPosition: images.map(() => c.bgPosition).join(', '),
        }}
      >
        <span className="box" style={c.box} />
      </div>
      <figcaption>{label}</figcaption>
    </figure>
  )
}

function Meter({ label, value, color }: { label: string; value: number; color?: string }) {
  return (
    <div className="meter">
      <span>{label}</span>
      <span className="v">{fmtNum(value, 2)}</span>
      <span className="bar" aria-hidden>
        <i style={{ width: `${Math.max(0, Math.min(1, value)) * 100}%`, background: color }} />
      </span>
    </div>
  )
}

export function Drill({ r, hotspotId, onPick }: { r: ProvenanceResult; hotspotId: string | null; onPick: (id: string) => void }) {
  const { meta } = useData()
  const h = r.hotspots.find((x) => x.hotspot_id === hotspotId) ?? r.hotspots[0]
  if (!h) return <p className="small muted">The rules found no hotspot on these dates.</p>
  const first = r.frames[0]
  const last = r.frames[r.frames.length - 1]
  const colors = meta.data?.classes ?? []
  const prio = r.legends.priority.find((x) => x.id === h.priority_level)
  const centreDiffers =
    h.trajectory.length > 0 && (h.trajectory[0] !== h.previous_class || h.trajectory[h.trajectory.length - 1] !== h.current_class)
  return (
    <div className="stack gap-20">
      <label className="field prov-pick">
        <span className="field-label">Hotspot</span>
        <select className="select" value={h.hotspot_id} onChange={(e) => onPick(e.target.value)}>
          {r.hotspots.map((x) => (
            <option key={x.hotspot_id} value={x.hotspot_id}>
              #{x.rank} · {x.previous_class} → {x.current_class} · {fmtHa(x.area_hectares)} · {x.priority_level.toLowerCase()}
            </option>
          ))}
        </select>
      </label>
      <div className="drill">
        <div className="stack gap-16">
          <div className="crops">
            <Crop images={[first.images.optical]} bbox={h.bounding_box} shape={r.shape} label={`Optical, ${first.date}`} />
            <Crop images={[last.images.optical]} bbox={h.bounding_box} shape={r.shape} label={`Optical, ${last.date}`} />
            <Crop images={[r.maps.priority, last.images.optical]} bbox={h.bounding_box} shape={r.shape} label="Priority over the last date" />
          </div>
          <p className="prov-prose">{describeHotspot(h)}</p>
          <p className="xs faint">
            <span className="prov-code">{h.hotspot_id}</span> · centre row <span className="num">{h.centroid_rc[0]}</span>, column{' '}
            <span className="num">{h.centroid_rc[1]}</span> · <span className="num">{fmtInt(h.area_pixels)}</span> pixels of 10 m ·{' '}
            <span className="num">{h.observations}</span> observations
          </p>
        </div>
        <div className="stack gap-16">
          <span className="prio prov-prio-lead">
            <i className="swatch round" style={{ background: prio?.color }} aria-hidden />
            {prio?.label ?? h.priority_level} priority
          </span>
          <div className="meters">
            <Meter label="Priority score" value={h.priority_score} color={prio?.color} />
            <Meter label="Confidence score" value={h.confidence} />
            <Meter label="Persistence" value={h.persistence_score} />
            <Meter label="Change size" value={h.change_magnitude} />
            <Meter label="Radar evidence" value={h.sar_evidence} color={SAR_COLOR} />
            <Meter label="Optical evidence" value={h.optical_evidence} color={OPT_COLOR} />
            <Meter label="Sensor agreement" value={h.sensor_agreement} />
          </div>
          <p className="xs faint">Every bar is a 0 to 1 score from fixed rules; none is a probability.</p>
        </div>
      </div>
      <section className="stack gap-12" aria-labelledby="pd-traj">
        <h3 id="pd-traj" className="title-s">
          Trajectory <span className="prov-h-note">class at the hotspot’s centre pixel, per date (rule classifier)</span>
        </h3>
        <p className="prov-prose muted">
          The change above ({h.previous_class} → {h.current_class}) is the majority over the whole hotspot; this row is one pixel at its centre,
          so it can differ.
          {centreDiffers && <b className="prov-ink"> Here it does: read the change from the maps, not from this row.</b>} Outlined dates differ
          from {h.previous_class}.
        </p>
        <div className="traj">
          {h.trajectory.map((c, k) => (
            <div key={k} className={c !== h.previous_class ? 'differs' : undefined}>
              <span className="t">{r.settings.dates[k] ?? `T${k + 1}`}</span>
              <span className="c">
                <i className="swatch" style={{ background: colors.find((x) => x.name === c)?.color }} aria-hidden />
                {c}
              </span>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
