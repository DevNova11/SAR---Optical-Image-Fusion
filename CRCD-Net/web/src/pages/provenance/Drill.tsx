// One hotspot up close: the place on every date with the class it had, and what is known about the change.
import type { Hotspot, ProvBarId, ProvenanceResult } from '../../lib/api'
import { fmtDate, fmtLat, fmtLon, fmtPct } from '../../lib/format'
import { cropAround, describeHotspot, nameOf, secondOpinion, sharperImages } from '../../lib/provenance'

export function Drill({ r, bar, h, colors, onMap }: { r: ProvenanceResult; bar: ProvBarId; h: Hotspot; colors: { name: string; color: string }[]; onMap: () => void }) {
  const last = r.frames[r.frames.length - 1]
  const c = cropAround(h.bounding_box, r.shape)
  const opinion = secondOpinion(h)
  const sharper = sharperImages(h)
  const crop = (images: string[], alt: string) => (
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
  )
  return (
    <article className="hot" aria-labelledby="hot-title" aria-live="polite">
      <header>
        <h3 id="hot-title">{nameOf(h)}</h3>
        <b>{fmtPct(h.likelihood, 0)} likely</b>
      </header>
      <ol className="crops">
        {r.frames.map((f, k) => {
          const t = h.trajectory[k]
          return (
            <li key={f.date} className={f.date === h.first_seen ? 'turn' : undefined}>
              {crop([f.images.optical], `The place on ${fmtDate(f.date)}: ${t.class.toLowerCase()}`)}
              <b>{fmtDate(f.date)}</b>
              <span className="series">
                <i className="swatch" style={{ background: colors.find((x) => x.name === t.class)?.color }} aria-hidden />
                {t.class}, {fmtPct(t.probability, 0)}
              </span>
            </li>
          )
        })}
        <li>
          {crop([r.bars[bar].maps.likelihood, last.images.optical], 'The pixels shown, over the last date')}
          <b>Pixels shown</b>
        </li>
      </ol>
      {describeHotspot(h).map((s) => (
        <p key={s}>{s}</p>
      ))}
      {opinion && <p>{opinion.text}</p>}
      {sharper && (
        <p>
          <a className="link" href={sharper} target="_blank" rel="noopener">
            Check it on Esri’s sharper images, 2014 to now
          </a>{' '}
          (new tab). The dates listed there are release dates; click its map for the day a picture was taken.
        </p>
      )}
      <p className="note">
        {h.lonlat && (
          <>
            {fmtLat(h.lonlat[1], 4)}, {fmtLon(h.lonlat[0], 4)}.{' '}
          </>
        )}
        <button type="button" className="link" onClick={onMap}>
          Show it on the map
        </button>
      </p>
    </article>
  )
}
