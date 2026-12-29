import { ImageOff } from 'lucide-react'
import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'

type State = 'loading' | 'ok' | 'error'

/** A picture that changes without a blank frame: the old one stays until the new one is in, then the new one fades in
 *  over it (styles/imagery.css). Fills its parent. */
export function FadeImg({
  src,
  alt,
  pixels,
  lazy,
  onState,
  style,
}: {
  src: string
  alt: string
  /** true pixels (label maps), never smoothed */
  pixels?: boolean
  lazy?: boolean
  onState?: (s: State) => void
  style?: CSSProperties
}) {
  const [state, setState] = useState<State>('loading')
  const [under, setUnder] = useState<string | null>(null) // the last picture that was fully in
  const img = useRef<HTMLImageElement>(null)
  const report = useRef(onState)
  report.current = onState
  // A cached picture can finish before this runs, and its load event then never re-fires: read the element's own
  // state instead of assuming 'loading'.
  useLayoutEffect(() => {
    const el = img.current
    setState(el?.complete && el.naturalWidth > 0 ? 'ok' : 'loading')
  }, [src])
  useEffect(() => {
    report.current?.(state)
    if (state !== 'ok') return
    const t = setTimeout(() => setUnder(src), 260) // once the fade is over, this one is the picture underneath
    return () => clearTimeout(t)
  }, [state, src])
  const cls = pixels ? ' pixels' : ''
  return (
    <>
      {under && under !== src && state !== 'error' && <img className={`fade loaded under${cls}`} src={under} alt="" aria-hidden style={style} />}
      <img
        key={src}
        ref={img}
        className={`fade${state === 'ok' ? ' loaded' : ''}${cls}`}
        src={src}
        alt={alt}
        loading={lazy ? 'lazy' : undefined}
        decoding="async"
        draggable={false}
        style={style}
        onLoad={() => setState('ok')}
        onError={() => setState('error')}
      />
    </>
  )
}

/** A small print: one image with a white border and a caption under it. No src: it says so in the same space. */
export function ImageTile({
  src,
  alt,
  caption,
  pixels,
  missing = 'Not available',
}: {
  src: string | null | undefined
  alt: string
  caption?: ReactNode
  pixels?: boolean
  missing?: string
}) {
  const [state, setState] = useState<State>('loading')
  const gone = !src || state === 'error'
  return (
    <figure className="tile">
      <div className={`tile-img${gone ? ' gone' : state === 'loading' ? ' waiting' : ''}`}>
        {src && <FadeImg src={src} alt={alt} pixels={pixels} lazy onState={setState} />}
        {gone && (
          <span className="tile-gone">
            <ImageOff size={17} aria-hidden /> {missing}
          </span>
        )}
      </div>
      {caption && <figcaption>{caption}</figcaption>}
    </figure>
  )
}
