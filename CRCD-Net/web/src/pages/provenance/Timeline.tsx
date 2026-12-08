// The T1…TN timeline: one scrubber steps every panel (optical, radar, land cover, fused, radar weight, mean weights,
// and the land-cover table) to the same date.
import { Pause, Play } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { Disclosure } from '../../components/ui'
import type { ProvFrameImage, ProvenanceResult } from '../../lib/api'
import { useData } from '../../lib/data'
import { fmtNum, fmtPct } from '../../lib/format'
import { OPT_COLOR, SAR_COLOR, ScreenImg, rovingIndex } from './common'

const PANELS: { key: ProvFrameImage; label: string; note: string }[] = [
  { key: 'optical', label: 'Optical', note: 'Sentinel‑2, one stretch for all dates' },
  { key: 'sar', label: 'Radar', note: 'Sentinel‑1 VV, VH false colour' },
  { key: 'landcover', label: 'Land cover', note: 'rule classifier' },
  { key: 'fused', label: 'Fused representation', note: 'input to the rules, not a fill' },
  { key: 'w_sar', label: 'Radar weight', note: 'hand‑built, dark = optical trusted' },
]

export function Timeline({ r }: { r: ProvenanceResult }) {
  const { meta } = useData()
  const n = r.frames.length
  const [i, setI] = useState(n - 1)
  const [playing, setPlaying] = useState(false)
  const stops = useRef<(HTMLButtonElement | null)[]>([])
  useEffect(() => {
    if (!playing) return
    const id = setInterval(() => setI((x) => (x + 1) % n), 1400)
    return () => clearInterval(id)
  }, [playing, n])
  const at = Math.min(i, n - 1)
  const f = r.frames[at]
  const colors = meta.data?.classes ?? []
  const pick = (k: number) => {
    setPlaying(false)
    setI(k)
  }
  const onKey = (e: React.KeyboardEvent) => {
    const k = rovingIndex(e.key, at, n)
    if (k === null) return
    e.preventDefault()
    pick(k)
    stops.current[k]?.focus()
  }
  return (
    <section className="prov-sec" aria-labelledby="pv-timeline">
      <div className="prov-sec-head">
        <h2 id="pv-timeline" className="title-m">
          Timeline
        </h2>
        <p className="small faint">Every panel shows the picked date; the arrow keys step the timeline.</p>
      </div>

      <div className="prov-scrub">
        <button
          type="button"
          className="btn small"
          onClick={() => setPlaying((p) => !p)}
          aria-label={playing ? 'Pause the sequence' : 'Play the dates in sequence'}
        >
          {playing ? <Pause size={15} strokeWidth={2.2} aria-hidden /> : <Play size={15} strokeWidth={2.2} aria-hidden />}
          <span className="prov-play-label">{playing ? 'Pause' : 'Play'}</span>
        </button>
        <div className="scrubber" role="radiogroup" aria-label="Date shown in every panel" onKeyDown={onKey} style={{ ['--n' as string]: n }}>
          <span className="fill" aria-hidden style={{ width: n > 1 ? `calc((100% - 100% / ${n}) * ${at / (n - 1)})` : 0 }} />
          {r.frames.map((fr, k) => (
            <button
              key={fr.date}
              ref={(el) => {
                stops.current[k] = el
              }}
              type="button"
              role="radio"
              aria-checked={k === at}
              aria-label={`T${k + 1}, ${fr.date}`}
              tabIndex={k === at ? 0 : -1}
              className={k < at ? 'past' : undefined}
              onClick={() => pick(k)}
            >
              <span className="stop" aria-hidden>
                {k + 1}
              </span>
              {/* the ISO date, broken after the year on a phone so eight dates still fit */}
              <span className="d" aria-hidden>
                <span>{fr.date.slice(0, 4)}</span>
                <span className="sep">-</span>
                <span>{fr.date.slice(5)}</span>
              </span>
            </button>
          ))}
        </div>
      </div>

      <div className="prov-frames">
        {PANELS.map((x) => (
          <figure key={x.key}>
            <figcaption>
              {x.label} <span>{x.note}</span>
            </figcaption>
            <div className="screen">
              <ScreenImg src={f.images[x.key]} alt={`${x.label}, ${f.date}`} />
            </div>
          </figure>
        ))}
        <figure>
          <figcaption>
            Mean weight per date <span>hand‑built reliability</span>
          </figcaption>
          <div className="prov-weights">
            <div className="legend">
              <span>
                <i className="swatch" style={{ background: SAR_COLOR }} aria-hidden /> Radar
              </span>
              <span>
                <i className="swatch" style={{ background: OPT_COLOR }} aria-hidden /> Optical
              </span>
            </div>
            <div className="relbars">
              {r.frames.map((fr, k) => {
                const s = fr.w_sar_mean ?? 0
                const o = fr.w_opt_mean ?? 0
                const tot = s + o || 1
                return (
                  <div key={fr.date} className={`relbar${k === at ? ' on' : ''}`}>
                    <span>{fr.date}</span>
                    <span className="track" aria-hidden>
                      <i style={{ width: `${(s / tot) * 100}%`, background: SAR_COLOR }} />
                      <i style={{ width: `${(o / tot) * 100}%`, background: OPT_COLOR }} />
                    </span>
                    <span className="v">
                      {fmtNum(fr.w_sar_mean, 2)} · {fmtNum(fr.w_opt_mean, 2)}
                    </span>
                  </div>
                )
              })}
            </div>
          </div>
        </figure>
      </div>

      <Disclosure summary="Land cover per date, share of the site (rule classifier)">
        <div className="table-wrap">
          <table className="table prov-classes">
            <thead>
              <tr>
                <th>Class</th>
                {r.frames.map((fr, k) => (
                  <th key={fr.date} className={`num${k === at ? ' on' : ''}`} aria-current={k === at ? 'date' : undefined}>
                    {fr.date}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {r.classes.map((c, ci) => (
                <tr key={c}>
                  <td>
                    <span className="row gap-8">
                      <i className="swatch" style={{ background: colors.find((x) => x.name === c)?.color }} aria-hidden />
                      {c}
                    </span>
                  </td>
                  {r.frames.map((fr, k) => (
                    <td key={fr.date} className={`num${k === at ? ' on' : ''}`}>
                      {fmtPct(fr.class_fractions[ci], 1)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Disclosure>
    </section>
  )
}
