import { ImageOff } from 'lucide-react'
import { useLayoutEffect, useRef, useState, type ReactNode } from 'react'

/** A square image card on a checkerboard (transparent = no data / not scored), with a shimmer while loading. */
export function ImageTile({
  src,
  alt,
  caption,
  tag,
  smooth,
  onClick,
  selected,
}: {
  src: string | null | undefined
  alt: string
  caption?: ReactNode
  tag?: ReactNode
  smooth?: boolean
  onClick?: () => void
  selected?: boolean
}) {
  const [state, setState] = useState<'loading' | 'ok' | 'error'>('loading')
  const img = useRef<HTMLImageElement>(null)
  // A cached image can finish before this runs, and its load event then never re-fires: so read the element's own
  // state instead of assuming 'loading' (that race left cached tiles invisible under the shimmer).
  useLayoutEffect(() => {
    const el = img.current
    if (!src) setState('error')
    else if (el?.complete && el.naturalWidth > 0) setState('ok')
    else setState('loading')
  }, [src])
  const body = (
    <div className={`tile${selected ? ' selected' : ''}`}>
      {tag && <div className="tile-tag">{tag}</div>}
      {src && (
        <img
          ref={img}
          src={src}
          alt={alt}
          loading="lazy"
          decoding="async"
          className={`${state === 'ok' ? 'loaded' : ''} ${smooth ? 'smooth' : ''}`}
          onLoad={() => setState('ok')}
          onError={() => setState('error')}
        />
      )}
      {state === 'loading' && <div className="shimmer" aria-hidden />}
      {state === 'error' && (
        <div className="row gap-8 small muted" style={{ position: 'absolute', inset: 0, justifyContent: 'center' }}>
          <ImageOff size={16} aria-hidden /> Not available
        </div>
      )}
    </div>
  )
  return (
    <figure className="figure">
      {onClick ? (
        <button type="button" className="tile-button" onClick={onClick} aria-pressed={selected}>
          {body}
        </button>
      ) : (
        body
      )}
      {caption && <figcaption>{caption}</figcaption>}
    </figure>
  )
}
