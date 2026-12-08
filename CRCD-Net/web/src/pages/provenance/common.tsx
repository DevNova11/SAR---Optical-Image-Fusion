// Pieces shared by the Provenance page's views (timeline, maps, register, detail, ablation).
import { useLayoutEffect, useRef, useState, type CSSProperties } from 'react'
import type { LegendEntry } from '../../lib/api'

export const SAR_COLOR = '#9085e9'
export const OPT_COLOR = '#34b27d'

/** An image in a dark screen that fades in once loaded (and is visible at once when it came from the cache). */
export function ScreenImg({ src, alt, className = '', style }: { src: string; alt: string; className?: string; style?: CSSProperties }) {
  const [ok, setOk] = useState(false)
  const img = useRef<HTMLImageElement>(null)
  useLayoutEffect(() => {
    const el = img.current
    setOk(!!el && el.complete && el.naturalWidth > 0)
  }, [src])
  return <img ref={img} src={src} alt={alt} decoding="async" className={`${className}${ok ? ' loaded' : ''}`} style={style} onLoad={() => setOk(true)} />
}

/** A rule-based priority level: its swatch, then its name (the colour never travels alone). */
export function PriorityLabel({ level, legend }: { level: string; legend: LegendEntry[] }) {
  const e = legend.find((x) => x.id === level)
  return (
    <span className="prio">
      <i className="swatch round" style={{ background: e?.color }} aria-hidden />
      {e?.label ?? level}
    </span>
  )
}

/** Save text as a file in the browser. */
export function download(name: string, text: string, type: string) {
  const url = URL.createObjectURL(new Blob([text], { type }))
  const a = document.createElement('a')
  a.href = url
  a.download = name
  document.body.appendChild(a)
  a.click()
  a.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

/** Roving focus for a row of radios or tabs: the arrow keys (and Home/End) pick the next index; the caller moves
 *  focus to it. `wrap` runs from the last back to the first. Returns null when the key is not one of these. */
export function rovingIndex(key: string, i: number, n: number, wrap = false): number | null {
  if (key === 'ArrowRight' || key === 'ArrowDown') return wrap ? (i + 1) % n : Math.min(n - 1, i + 1)
  if (key === 'ArrowLeft' || key === 'ArrowUp') return wrap ? (i - 1 + n) % n : Math.max(0, i - 1)
  if (key === 'Home') return 0
  if (key === 'End') return n - 1
  return null
}
