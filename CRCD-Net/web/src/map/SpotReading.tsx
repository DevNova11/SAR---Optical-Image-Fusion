import type { Map as MapLibreMap, MapMouseEvent } from 'maplibre-gl'
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import type { Bounds } from '../lib/api'
import { fmtLat, fmtLon } from '../lib/format'
import { entryAt, type Spot } from '../lib/spot'

const cache = new Map<string, Promise<ImageData | null>>()

async function load(url: string): Promise<ImageData | null> {
  const img = new Image()
  img.src = url
  await img.decode()
  const c = document.createElement('canvas')
  c.width = img.naturalWidth
  c.height = img.naturalHeight
  const ctx = c.getContext('2d', { willReadFrequently: true })
  ctx?.drawImage(img, 0, 0)
  return ctx?.getImageData(0, 0, c.width, c.height) ?? null
}

/** The pixels of a picture; the last few are kept. */
function pixels(url: string): Promise<ImageData | null> {
  const known = cache.get(url)
  if (known) return known
  const p = load(url).catch(() => null)
  cache.set(url, p)
  if (cache.size > 20) cache.delete(cache.keys().next().value!)
  return p
}

interface Place {
  /** shares of the scene's width and height, from its top left corner */
  x: number
  y: number
  /** in the frame, in px */
  left: number
  top: number
}

const REST = 220 // ms the pointer has to rest before the slip appears, so that crossing the map does not flash it
const GAP = 16

/** A slip of paper at the pointer, or where one tapped: what the maps say about that place, and where it is. */
export function SpotReading({ map, bounds, spot }: { map: MapLibreMap; bounds: Bounds; spot: Spot }) {
  const [at, setAt] = useState<Place | null>(null)
  const [read, setRead] = useState<{ of: string; data: (ImageData | null)[] } | null>(null)
  const slip = useRef<HTMLDivElement>(null)
  const urls = spot.plates.map((p) => p.url).join('|')
  const active = at !== null
  const [s, w, n, e] = bounds

  useEffect(() => {
    let timer = 0
    let open = false
    const show = (p: Place | null) => {
      window.clearTimeout(timer)
      if (p || open) setAt(p)
      open = p !== null
    }
    const place = (ev: MapMouseEvent): Place | null => {
      const x = (ev.lngLat.lng - w) / (e - w)
      const y = (n - ev.lngLat.lat) / (n - s)
      return x >= 0 && x < 1 && y >= 0 && y < 1 ? { x, y, left: ev.point.x, top: ev.point.y } : null
    }
    const move = (ev: MapMouseEvent) => {
      if (map.isMoving()) return
      const p = place(ev)
      if (open || !p) return show(p)
      window.clearTimeout(timer)
      timer = window.setTimeout(() => show(p), REST)
    }
    const tap = (ev: MapMouseEvent) => show(place(ev))
    const away = () => show(null)
    map.on('mousemove', move)
    map.on('click', tap)
    map.on('mouseout', away)
    map.on('movestart', away)
    return () => {
      window.clearTimeout(timer)
      map.off('mousemove', move)
      map.off('click', tap)
      map.off('mouseout', away)
      map.off('movestart', away)
    }
  }, [map, s, w, n, e])

  // the pictures are read when someone first points at them
  useEffect(() => {
    if (!active) return
    let live = true
    void Promise.all(urls.split('|').map(pixels)).then((data) => live && setRead({ of: urls, data }))
    return () => {
      live = false
    }
  }, [active, urls])

  const rows = at && read?.of === urls ? spot.rows(spot.plates.map((p, i) => (read.data[i] ? entryAt(read.data[i], at.x, at.y, p.key) : null))) : []

  // beside the pointer, on the side where there is room
  useLayoutEffect(() => {
    const el = slip.current
    const box = el?.offsetParent
    if (!el || !box || !at) return
    const fits = (pos: number, size: number, all: number) => (pos + GAP + size <= all - 8 ? pos + GAP : Math.max(8, pos - GAP - size))
    el.style.transform = `translate(${Math.min(fits(at.left, el.offsetWidth, box.clientWidth), box.clientWidth - el.offsetWidth - 8)}px, ${fits(at.top, el.offsetHeight, box.clientHeight)}px)`
  })

  if (!at || !rows.length) return null
  return (
    <>
      <i className="spot-mark" style={{ left: at.left, top: at.top }} aria-hidden />
      <div className="spot" ref={slip} aria-hidden>
        <dl>
          {rows.map((r) => (
            <div key={r.name}>
              <dt>{r.name}</dt>
              <dd>
                {r.color && <i className="swatch" style={{ background: r.color }} />}
                {r.value}
              </dd>
            </div>
          ))}
        </dl>
        <small>
          {fmtLat(n - at.y * (n - s), 4)}, {fmtLon(w + at.x * (e - w), 4)}
        </small>
      </div>
    </>
  )
}
