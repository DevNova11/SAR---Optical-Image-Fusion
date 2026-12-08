import type { ExpressionSpecification, StyleSpecification } from '@maplibre/maplibre-gl-style-spec'
import { Map as MapLibreMap, type GeoJSONSource, type MapLayerMouseEvent, type PaddingOptions } from 'maplibre-gl'
import { Earth } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { TipRows, useTooltip } from '../components/Tooltip'
import type { Aoi } from '../lib/api'
import { SPLIT_COLORS } from '../lib/colors'
import { fmtLat, fmtLon, prettyAoi } from '../lib/format'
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
}: {
  aois: Aoi[]
  selected?: string
  onSelect: (aoi: string) => void
  /** Padding that moves the globe's centre off the frame's centre (e.g. clear of copy on the left). */
  focusPadding?: () => PaddingOptions
  /** Share of the frame's height the globe's diameter fills at first. */
  fill?: number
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
  const cb = useRef({ onSelect, aois, tip, focusPadding })
  cb.current = { onSelect, aois, tip, focusPadding }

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
        cooperativeGestures: true,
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
      const color: ExpressionSpecification = ['match', ['get', 'split'], 'train', colors.train, 'val', colors.val, colors.unassigned]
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
              ['Split', a.split],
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
    let raf = 0
    let last = performance.now()
    const spin = (t: number) => {
      const dt = Math.min(100, t - last)
      last = t
      if (!REDUCED && !interacted.current && ready.current && !m.isMoving() && m.getZoom() < 3.2) {
        const c = m.getCenter()
        m.setCenter([c.lng + dt * 0.0025, c.lat])
      }
      raf = requestAnimationFrame(spin)
    }
    raf = requestAnimationFrame(spin)
    return () => {
      window.removeEventListener('resize', pad)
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

  const wholeEarth = () => {
    const m = map.current
    if (!m || !el.current) return
    m.flyTo({ center: HOME_CENTER, zoom: fitZoom(el.current.clientHeight, fill), padding: focusPadding?.(), speed: 1.2, essential: false })
  }

  return (
    <>
      <div ref={el} className="map" aria-label="Globe with the train and validation sites. Drag to turn it, Ctrl + scroll to zoom." role="region" />
      {away && (
        <button type="button" className="map-reset" onClick={wholeEarth}>
          <Earth size={15} strokeWidth={2} aria-hidden /> Whole Earth
        </button>
      )}
      {tip.node}
    </>
  )
}
