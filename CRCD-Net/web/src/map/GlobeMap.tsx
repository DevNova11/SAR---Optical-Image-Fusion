import type { ExpressionSpecification, StyleSpecification } from '@maplibre/maplibre-gl-style-spec'
import { Map as MapLibreMap, type GeoJSONSource, type MapLayerMouseEvent, type MapMouseEvent, type PaddingOptions } from 'maplibre-gl'
import './setup' // the worker URL, set once before the first map (kept out of the main bundle)
import { Earth } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { TipRows, useTooltip } from '../components/Tooltip'
import { splitName } from '../components/ui'
import type { Aoi, BBox } from '../lib/api'
import { SPLIT_COLORS } from '../lib/colors'
import { fmtLat, fmtLon, prettyAoi } from '../lib/format'
import { boxFrom } from '../lib/live'
import { ESRI_IMAGERY, NIGHT_LIGHTS } from './tiles'

/** The night Earth for Home's dark stage, whatever the page theme: VIIRS night lights with a blue atmosphere,
 *  the daytime imagery fading in only when the camera flies down to a site. */
function style(): StyleSpecification {
  return {
    version: 8,
    projection: { type: 'globe' },
    sources: { night: NIGHT_LIGHTS, day: ESRI_IMAGERY },
    sky: {
      'sky-color': '#0c0c0e',
      'horizon-color': '#2f62c4',
      'atmosphere-blend': ['interpolate', ['linear'], ['zoom'], 0, 1, 5, 1, 8, 0],
    },
    layers: [
      {
        id: 'space',
        type: 'background',
        paint: { 'background-color': '#0c0c0e' },
      },
      {
        id: 'night',
        type: 'raster',
        source: 'night',
        paint: {
          'raster-opacity': ['interpolate', ['linear'], ['zoom'], 5, 1, 7, 0.15],
          'raster-fade-duration': 300,
        },
      },
      {
        id: 'day',
        type: 'raster',
        source: 'day',
        paint: {
          'raster-opacity': ['interpolate', ['linear'], ['zoom'], 4.5, 0, 7, 1],
          'raster-saturation': -0.15,
          'raster-brightness-max': 0.82,
          'raster-fade-duration': 300,
        },
      },
    ],
  }
}

/** Zoom at which the globe's diameter fills about ``fill`` of the frame's height (MapLibre: a 512 px world at zoom
 *  0, and the globe drawn a little smaller than that world, so a radius of 0.6 × height fills about 92%). */
export function fitZoom(height: number, fill = 0.92): number {
  const radius = Math.max(120, height) * 0.6 * (fill / 0.92)
  return Math.log2((2 * Math.PI * radius) / 512)
}

function geojson(aois: Aoi[]): GeoJSON.FeatureCollection<GeoJSON.Point> {
  return {
    type: 'FeatureCollection',
    features: aois
      .filter((a) => a.center)
      .map((a) => ({
        type: 'Feature',
        id: a.aoi,
        properties: { aoi: a.aoi, split: a.split },
        geometry: { type: 'Point', coordinates: [a.center![1], a.center![0]] },
      })),
  }
}

function boxGeojson(b: BBox | null | undefined): GeoJSON.FeatureCollection<GeoJSON.Polygon> {
  if (!b) return { type: 'FeatureCollection', features: [] }
  const [w, s, e, n] = b
  return {
    type: 'FeatureCollection',
    features: [{ type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: [[[w, s], [e, s], [e, n], [w, n], [w, s]]] } }],
  }
}

const REDUCED = typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
const HOME_CENTER: [number, number] = [70, 14]
/** Deep enough to see a site's fields and roads; beyond it Esri has no imagery for much of rural India and draws
 *  grey "Map data not yet available" tiles. */
const MAX_ZOOM = 15

/** The night Earth with the sites as dots. Slowly turns until someone touches it; page scrolling passes through
 *  (cooperative gestures: Ctrl + scroll or two fingers to zoom). */
export function GlobeMap({
  aois,
  selected,
  onSelect,
  focusPadding,
  fill = 0.92,
  drawing = false,
  box,
  boxOk = true,
  onBox,
  focusBox,
  cooperative = true,
  spin = true,
}: {
  aois: Aoi[]
  selected?: string
  onSelect: (aoi: string) => void
  /** Padding that moves the globe's centre off the frame's centre (e.g. clear of copy on the left). */
  focusPadding?: () => PaddingOptions
  /** Share of the frame's height the globe's diameter fills at first. */
  fill?: number
  /** Box-drawing mode (the Any area page): a drag draws a box instead of turning the globe. */
  drawing?: boolean
  /** The box to show, [west, south, east, north]. */
  box?: BBox | null
  /** false: draw the box in the warning colour (too small, too big). */
  boxOk?: boolean
  onBox?: (b: BBox) => void
  /** Fly to this box whenever it changes (a typed centre point, a picked live area). */
  focusBox?: BBox | null
  /** false on a page that is a map tool: plain scroll zooms (Home keeps Ctrl + scroll so the page scrolls). */
  cooperative?: boolean
  /** false: the globe stays still until moved (the Any area page, a map tool). The idle spin redraws every frame,
   *  which is costly on a busy CPU or in software rendering. */
  spin?: boolean
}) {
  const el = useRef<HTMLDivElement>(null)
  const map = useRef<MapLibreMap | null>(null)
  const ready = useRef(false)
  // work that waits for the dots layer (data, selection); flushed once the style is in, not when every tile is
  const pending = useRef<(() => void)[]>([])
  const whenReady = (fn: () => void) => (ready.current ? fn() : pending.current.push(fn))
  const interacted = useRef(false)
  const tip = useTooltip()
  const [away, setAway] = useState(false) // zoomed in past the whole-Earth view: offer the way back
  const cb = useRef({ onSelect, aois, tip, focusPadding, drawing, onBox })
  cb.current = { onSelect, aois, tip, focusPadding, drawing, onBox }

  useEffect(() => {
    if (!el.current) return
    let m: MapLibreMap
    try {
      m = new MapLibreMap({
        container: el.current,
        style: style(),
        center: HOME_CENTER,
        zoom: fitZoom(el.current.clientHeight, fill),
        maxZoom: MAX_ZOOM,
        attributionControl: { compact: true },
        cooperativeGestures: cooperative,
        maxPitch: 0,
        renderWorldCopies: false,
      })
    } catch {
      return // no WebGL: the page still works without the globe
    }
    map.current = m
    const pad = () => cb.current.focusPadding && m.setPadding(cb.current.focusPadding())
    pad()
    window.addEventListener('resize', pad)
    // the dots go on as soon as the style is in: 'load' also waits for every night-lights tile, and one slow tile from
    // NASA GIBS would otherwise hold the sites back
    const setup = () => {
      if (ready.current || !m.isStyleLoaded()) return
      ready.current = true
      const colors = SPLIT_COLORS.dark // the stage is black in both themes
      const color: ExpressionSpecification = ['match', ['get', 'split'], 'train', colors.train, 'val', colors.val, 'live', colors.live, colors.unassigned]
      // a drawn box, under the dots
      m.addSource('box', { type: 'geojson', data: boxGeojson(null) })
      m.addLayer({ id: 'box-fill', type: 'fill', source: 'box', paint: { 'fill-color': '#5b93ff', 'fill-opacity': 0.16 } })
      m.addLayer({ id: 'box-line', type: 'line', source: 'box', paint: { 'line-color': '#85adff', 'line-width': 2 } })
      m.addSource('aois', { type: 'geojson', data: geojson(cb.current.aois) })
      // a soft light under each dot, so the sites read as lights on the night Earth rather than map pins
      m.addLayer({
        id: 'aoi-glow',
        type: 'circle',
        source: 'aois',
        paint: { 'circle-radius': 15, 'circle-color': color, 'circle-blur': 1, 'circle-opacity': 0.55 },
      })
      m.addLayer({
        id: 'aoi-dot',
        type: 'circle',
        source: 'aois',
        paint: {
          'circle-radius': 5,
          'circle-color': color,
          'circle-stroke-width': 1,
          'circle-stroke-color': '#ffffff',
        },
      })
      m.addLayer({
        id: 'aoi-selected',
        type: 'circle',
        source: 'aois',
        filter: ['==', ['get', 'aoi'], ''],
        paint: {
          'circle-radius': 12,
          'circle-opacity': 0,
          'circle-stroke-width': 3,
          'circle-stroke-color': '#ffffff',
        },
      })
      m.on('mouseenter', 'aoi-dot', () => (m.getCanvas().style.cursor = 'pointer'))
      m.on('mouseleave', 'aoi-dot', () => {
        m.getCanvas().style.cursor = ''
        cb.current.tip.hide()
      })
      m.on('mousemove', 'aoi-dot', (e: MapLayerMouseEvent) => {
        const f = e.features?.[0]
        const a = cb.current.aois.find((x) => x.aoi === f?.properties?.aoi)
        if (!a) return
        cb.current.tip.show(
          e.originalEvent,
          <TipRows
            title={prettyAoi(a.aoi)}
            rows={[
              ['Split', splitName(a.split)],
              ['Position', `${fmtLat(a.center?.[0])} ${fmtLon(a.center?.[1])}`],
              ['Dates', String(a.dates.length)],
            ]}
          />,
        )
      })
      m.on('click', 'aoi-dot', (e: MapLayerMouseEvent) => {
        const a = e.features?.[0]?.properties?.aoi
        if (a) cb.current.onSelect(String(a))
      })
      const queued = pending.current
      pending.current = []
      queued.forEach((fn) => fn())
    }
    m.once('style.load', setup)
    m.once('load', setup)
    const home = fitZoom(el.current.clientHeight, fill)
    m.on('zoomend', () => setAway(m.getZoom() > home + 0.6))
    const stop = () => (interacted.current = true)
    m.on('mousedown', stop)
    m.on('touchstart', stop)
    m.on('wheel', stop)
    // box drawing: press, drag, release; the globe does not turn meanwhile
    let start: [number, number] | null = null
    const showBox = (b: BBox | null) => (m.getSource('box') as GeoJSONSource | undefined)?.setData(boxGeojson(b))
    m.on('mousedown', (e: MapMouseEvent) => {
      if (!cb.current.drawing || e.originalEvent.button !== 0) return
      e.preventDefault()
      start = [e.lngLat.lng, e.lngLat.lat]
      m.dragPan.disable()
    })
    m.on('mousemove', (e: MapMouseEvent) => {
      if (start) showBox(boxFrom(start, [e.lngLat.lng, e.lngLat.lat]))
    })
    const finish = (e: MapMouseEvent) => {
      if (!start) return
      const b = boxFrom(start, [e.lngLat.lng, e.lngLat.lat])
      start = null
      m.dragPan.enable()
      if (b[2] > b[0] && b[3] > b[1]) cb.current.onBox?.(b)
    }
    m.on('mouseup', finish)
    // released outside the map: drop the half-drawn box and give the globe back its drag
    const cancel = () => {
      if (!start) return
      start = null
      m.dragPan.enable()
    }
    window.addEventListener('mouseup', cancel)
    let raf = 0
    let last = performance.now()
    const turn = (t: number) => {
      const dt = Math.min(100, t - last)
      last = t
      if (interacted.current) return // touched once: the globe stays where the visitor left it, and the loop ends
      if (ready.current && !m.isMoving() && m.getZoom() < 3.2) {
        const c = m.getCenter()
        m.setCenter([c.lng + dt * 0.0025, c.lat])
      }
      raf = requestAnimationFrame(turn)
    }
    if (spin && !REDUCED) raf = requestAnimationFrame(turn)
    return () => {
      window.removeEventListener('resize', pad)
      window.removeEventListener('mouseup', cancel)
      cancelAnimationFrame(raf)
      m.remove()
      map.current = null
      ready.current = false
      pending.current = []
    }
    // the map is created once; theme and data are applied by the effects below
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    const m = map.current
    if (!m) return
    whenReady(() => (m.getSource('aois') as GeoJSONSource | undefined)?.setData(geojson(aois)))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [aois])

  useEffect(() => {
    const m = map.current
    if (!m || !selected) return
    const a = aois.find((x) => x.aoi === selected)
    const apply = () => {
      m.setFilter('aoi-selected', ['==', ['get', 'aoi'], selected])
      if (a?.center) {
        interacted.current = true
        m.flyTo({
          center: [a.center[1], a.center[0]],
          zoom: Math.max(m.getZoom(), 2.8),
          padding: focusPadding?.(),
          speed: 0.9,
          curve: 1.5,
          essential: false,
        })
      }
    }
    whenReady(apply)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selected, aois, focusPadding])

  useEffect(() => {
    const m = map.current
    if (!m) return
    whenReady(() => {
      ;(m.getSource('box') as GeoJSONSource | undefined)?.setData(boxGeojson(box))
      m.setPaintProperty('box-fill', 'fill-color', boxOk ? '#5b93ff' : '#e0a447')
      m.setPaintProperty('box-line', 'line-color', boxOk ? '#85adff' : '#e0a447')
    })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [box, boxOk])

  useEffect(() => {
    const m = map.current
    if (m) m.getCanvas().style.cursor = drawing ? 'crosshair' : ''
  }, [drawing])

  useEffect(() => {
    const m = map.current
    if (!m || !focusBox) return
    const [w, s, e, n] = focusBox
    whenReady(() => {
      interacted.current = true
      m.fitBounds([[w, s], [e, n]], { padding: 80, maxZoom: 14, duration: REDUCED ? 0 : 2200, essential: false })
    })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [focusBox])

  const wholeEarth = () => {
    const m = map.current
    if (!m || !el.current) return
    m.flyTo({ center: HOME_CENTER, zoom: fitZoom(el.current.clientHeight, fill), padding: focusPadding?.(), speed: 1.2, essential: false })
  }

  return (
    <>
      <div
        ref={el}
        className="map"
        aria-label={
          // the zoom hint follows the gesture setting: Home keeps Ctrl + scroll, a map-tool page zooms on a plain scroll
          drawing
            ? `Globe in box-drawing mode: press and drag to draw a box. ${cooperative ? 'Ctrl + scroll' : 'Scroll'} to zoom.`
            : `Globe with the train and validation sites. Drag to turn it, ${cooperative ? 'Ctrl + scroll' : 'scroll'} to zoom.`
        }
        role="region"
      />
      {away && (
        <button type="button" className="map-reset" onClick={wholeEarth}>
          <Earth size={15} strokeWidth={2} aria-hidden /> Whole Earth
        </button>
      )}
      {tip.node}
    </>
  )
}
