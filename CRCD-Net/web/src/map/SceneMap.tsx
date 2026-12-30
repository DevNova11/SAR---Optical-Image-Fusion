import type { Map as MapLibreMap } from 'maplibre-gl'
import { useCallback, useEffect, useLayoutEffect, useRef, useState, type ReactNode, type RefObject } from 'react'
import { FadeImg } from '../components/ImageTile'
import { BasemapCredit, Print, PrintScale } from '../components/Print'
import type { Bounds } from '../lib/api'
import { fitRect, metresPerPx, scaleBar } from '../lib/scale'
import type { Spot } from '../lib/spot'
import { still } from '../lib/view'
import type { OverlayState } from './overlay'
import { SpotReading } from './SpotReading'
import { ZoomButtons } from './ZoomButtons'

export interface MapPicture {
  url: string | null
  /** what it shows, also its alternative text */
  label: string
  /** a label map: drawn as true pixels */
  pixels?: boolean
  /** the part of the frame it may cover (a CSS clip-path), for a divider */
  clip?: string
  /** greyed, so that what lies over it stands out */
  dim?: boolean
}

/** Room left around the scene when it is fitted, so its surroundings show where it is. */
const PAD = 20

/** A scene as a print you can zoom and pan, on a satellite basemap. One map draws the surroundings; the scene's own
 *  pictures are plain images laid over it and moved with the camera. So they are on screen at once (the map joins
 *  when it is ready), they change without a blank frame, and a divider between two of them is a clip, not a second
 *  map. The scale in the margin follows the zoom. Without WebGL the pictures still show. */
export function SceneMap({
  bounds,
  scene,
  pictures,
  opacity = 1,
  label,
  strip,
  legend,
  className,
  frame,
  onPicture,
  onPick,
  spot,
  children,
}: {
  bounds: Bounds | null
  /** names the place: when it changes the old pictures go at once instead of fading into another site's */
  scene: string
  pictures: MapPicture[]
  opacity?: number
  label: string
  strip: ReactNode
  /** what the colours of the pictures mean */
  legend?: ReactNode
  className?: string
  frame?: RefObject<HTMLDivElement | null>
  onPicture?: (index: number, state: OverlayState) => void
  /** a click on the scene, as shares of its width and height from the top left corner */
  onPick?: (x: number, y: number) => void
  /** what the maps say at the place under the pointer */
  spot?: Spot
  children?: ReactNode
}) {
  const own = useRef<HTMLDivElement>(null)
  const box = frame ?? own
  const host = useRef<HTMLDivElement>(null)
  const layers = useRef<(HTMLDivElement | null)[]>([])
  const bar = useRef<HTMLElement>(null)
  const dist = useRef<HTMLSpanElement>(null)
  const map = useRef<MapLibreMap | null>(null)
  const at = useRef(bounds)
  at.current = bounds
  const pick = useRef(onPick)
  pick.current = onPick
  const [ready, setReady] = useState(false)
  const [away, setAway] = useState(false) // the visitor moved the map: offer the way back
  const moved = useRef(false)

  const place = useCallback(() => {
    const b = at.current
    const el = box.current
    if (!b || !el) return
    let r: { x: number; y: number; w: number; h: number }
    if (map.current) {
      const p = map.current.project([b[1], b[2]])
      const q = map.current.project([b[3], b[0]])
      r = { x: p.x, y: p.y, w: q.x - p.x, h: q.y - p.y }
    } else r = fitRect(b, el.clientWidth, el.clientHeight, PAD)
    el.style.setProperty('--ratio', (r.w / r.h).toFixed(4)) // on paper the scene fills the frame (paper.css)
    for (const d of layers.current) {
      if (!d) continue
      d.style.transform = `translate(${r.x}px, ${r.y}px)`
      d.style.width = `${r.w}px`
      d.style.height = `${r.h}px`
    }
    const s = scaleBar(metresPerPx(b, r.w))
    if (!s || !bar.current || !dist.current) return
    bar.current.style.width = `${s.px}px`
    dist.current.textContent = s.label
  }, [box])

  const fit = useCallback((duration = 0) => {
    const b = at.current
    moved.current = false
    setAway(false)
    if (b)
      map.current?.fitBounds(
        [
          [b[1], b[0]],
          [b[3], b[2]],
        ],
        { padding: PAD, duration: still() ? 0 : duration, essential: true },
      )
  }, [])

  // every render may bring a new picture that has no place yet
  useLayoutEffect(place)

  const known = !!bounds
  useEffect(() => {
    if (!known || !host.current) return
    let gone = false
    const start = async () => {
      const { createBasemap } = await import('./basemap').catch(() => ({ createBasemap: null }))
      if (gone || !host.current || !at.current || !createBasemap) return
      let m: MapLibreMap
      try {
        m = createBasemap(host.current, at.current, PAD, label)
      } catch {
        return // no WebGL: the pictures stay, without surroundings or zoom
      }
      map.current = m
      const leave = () => {
        if (moved.current) return
        moved.current = true
        setAway(true)
      }
      m.on('move', place)
      m.on('click', (e) => {
        const b = at.current
        if (!b || !pick.current) return
        const x = (e.lngLat.lng - b[1]) / (b[3] - b[1])
        const y = (b[2] - e.lngLat.lat) / (b[2] - b[0])
        if (x >= 0 && x < 1 && y >= 0 && y < 1) pick.current(x, y)
      })
      m.on('dragstart', leave)
      m.on('zoomstart', (e) => {
        if ((e as { originalEvent?: unknown }).originalEvent) leave()
      })
      m.on('resize', () => (moved.current ? place() : fit()))
      place()
      setReady(true)
    }
    // the pictures first; the map when the browser has a moment
    const idle = typeof window.requestIdleCallback === 'function'
    const id = idle ? window.requestIdleCallback(start, { timeout: 700 }) : window.setTimeout(start, 250)
    return () => {
      gone = true
      if (idle) window.cancelIdleCallback(id)
      else window.clearTimeout(id)
      map.current?.remove()
      map.current = null
      setReady(false)
    }
    // the map is made once; the effects below move it
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [known])

  const where = bounds?.join()
  useEffect(() => {
    fit()
    place()
  }, [where, fit, place])

  useEffect(() => {
    const el = box.current
    if (!el || typeof ResizeObserver === 'undefined') return
    const ro = new ResizeObserver(() => !map.current && place())
    ro.observe(el)
    return () => ro.disconnect()
  }, [box, place])

  const zoom = (by: 1 | -1) => {
    moved.current = true
    setAway(true)
    map.current?.easeTo({ zoom: map.current.getZoom() + by, duration: still() ? 0 : 260, essential: true })
  }

  return (
    <Print
      className={`scene${className ? ` ${className}` : ''}`}
      frame={box}
      strip={strip}
      legend={legend}
      credit={<BasemapCredit />}
      scale={
        <>
          <span className="scale">
            <i ref={bar} aria-hidden />
            <span ref={dist} />
          </span>
          {bounds && (
            <span className="on-paper" aria-hidden>
              <PrintScale bounds={bounds} />
            </span>
          )}
        </>
      }
    >
      <div ref={host} className="map" />
      {pictures.map((p, i) => (
        <div className="scene-layer" key={i} style={p.clip ? { clipPath: p.clip } : undefined}>
          <div className={`scene-box${i === 0 ? ' edge' : ''}${p.dim ? ' dim' : ''}`} ref={(el) => void (layers.current[i] = el)} style={{ opacity }}>
            {p.url && <FadeImg key={scene} src={p.url} alt={p.label} pixels={p.pixels} onState={(s) => onPicture?.(i, s === 'ok' ? 'ready' : s === 'error' ? 'failed' : 'loading')} />}
          </div>
        </div>
      ))}
      {children}
      {ready && <ZoomButtons onZoom={zoom} onReset={() => fit(500)} away={away} whole="Show the whole scene" />}
      {ready && spot && bounds && map.current && <SpotReading map={map.current} bounds={bounds} spot={spot} />}
    </Print>
  )
}
