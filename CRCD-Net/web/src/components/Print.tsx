import { useEffect, useRef, type ReactNode, type Ref } from 'react'
import type { Bounds } from '../lib/api'
import { niceShare } from '../lib/scale'
import { FadeImg } from './ImageTile'
import { radioKeys } from './ui'

/** A satellite image as a print: white border, thin neatline, a fiducial tick at the middle of each side, and a margin
 *  strip with the place, date and sensor on the left and a true scale on the right. `credit` runs up the right margin,
 *  as a picture credit does. `legend` says what the colours mean, in a corner of the picture or, on a phone, under it. */
export function Print({
  children,
  strip,
  scale,
  credit,
  legend,
  className,
  frame,
}: {
  children: ReactNode
  strip: ReactNode
  scale?: ReactNode
  credit?: ReactNode
  legend?: ReactNode
  className?: string
  /** the box the picture fills */
  frame?: Ref<HTMLDivElement>
}) {
  return (
    <figure className={`print${className ? ` ${className}` : ''}`}>
      <div className="print-img">
        <div className="print-frame" ref={frame}>
          {children}
        </div>
        {credit && <small className="print-credit">{credit}</small>}
      </div>
      {legend && <div className="map-key">{legend}</div>}
      <figcaption className="print-strip">
        <span className="print-what">{strip}</span>
        {scale}
      </figcaption>
    </figure>
  )
}

/** The scale of a print whose picture fills the whole width of its frame: a round distance, drawn to scale. */
export function PrintScale({ bounds }: { bounds: Bounds }) {
  const s = niceShare(bounds)
  if (!s) return null
  return (
    <span className="scale">
      <i style={{ width: `${(s.share * 100).toFixed(2)}cqw` }} aria-hidden />
      <span>{s.label}</span>
    </span>
  )
}

/** Esri's credit for the basemap around a scene. */
export function BasemapCredit() {
  return (
    <>
      Basemap:{' '}
      <a href="https://www.esri.com/" target="_blank" rel="noopener">
        Esri
      </a>
      , Maxar, Earthstar Geographics
    </>
  )
}

export interface Thumb {
  id: string
  label: string
  src: string | null
  /** the second of two pictures that are shown with a divider: it takes the right half of the small print */
  pair?: string | null
  /** a label map: true pixels */
  pixels?: boolean
  /** a picture under this one, for an overlay that is partly clear; it is shown greyed */
  under?: string | null
  title?: string
}

/** Small prints beside a large one: the one with the ink border is the one on show. A radio group (arrow keys move).
 *  With a `value` that is none of them, nothing is marked and the first one takes the keyboard's focus. */
export function Thumbs({ items, value, onChange, label }: { items: Thumb[]; value: string; onChange: (id: string) => void; label: string }) {
  const el = useRef<HTMLDivElement>(null)
  const entry = (items.find((t) => t.id === value) ?? items.find((t) => t.src))?.id
  // where the row scrolls (narrow screens), keep the chosen print in sight without moving the page
  useEffect(() => {
    const row = el.current
    const on = row?.querySelector<HTMLElement>('[aria-checked="true"]')
    if (!row || !on || row.scrollWidth <= row.clientWidth) return
    row.scrollTo?.({ left: on.offsetLeft - (row.clientWidth - on.offsetWidth) / 2, behavior: 'smooth' })
  }, [value])
  return (
    <div
      className="thumbs"
      role="radiogroup"
      aria-label={label}
      ref={el}
      onKeyDown={radioKeys(
        items.map((t) => ({ value: t.id, disabled: !t.src })),
        value,
        onChange,
      )}
    >
      {items.map((t) => {
        const on = t.id === value
        return (
          <button
            key={t.id}
            type="button"
            role="radio"
            aria-checked={on}
            tabIndex={t.id === entry ? 0 : -1}
            disabled={!t.src}
            title={t.title}
            onClick={() => onChange(t.id)}
          >
            <span className={`thumb-img${t.pair ? ' pair' : ''}`}>
              {t.under && (
                <span className="thumb-under">
                  <FadeImg src={t.under} alt="" />
                </span>
              )}
              {t.src && <FadeImg src={t.src} alt="" pixels={t.pixels} />}
              {t.pair && (
                <span className="thumb-half">
                  <FadeImg src={t.pair} alt="" pixels={t.pixels} />
                </span>
              )}
            </span>
            <span className="thumb-name">{t.label}</span>
          </button>
        )
      })}
    </div>
  )
}
