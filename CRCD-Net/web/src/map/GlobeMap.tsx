import type { ExpressionSpecification } from '@maplibre/maplibre-gl-style-spec'
import { Map as MapLibreMap, type GeoJSONSource, type MapLayerMouseEvent, type MapMouseEvent, type MapTouchEvent } from 'maplibre-gl'
import './setup' // the worker URL and MapLibre's styles, with the first map
import { useEffect, useRef, useState } from 'react'
import { TipRows, useTooltip } from '../components/Tooltip'
import { splitName } from '../components/ui'
import type { Aoi, BBox } from '../lib/api'
import { prettyAoi } from '../lib/format'
import { boxFrom } from '../lib/live'
import { still } from '../lib/view'
import { ESRI_IMAGERY } from './tiles'
import { ZoomButtons } from './ZoomButtons'

/** Zoom at which the globe's diameter fills about ``fill`` of the frame's shorter side (MapLibre: a 512 px world at
 *  zoom 0, and the globe drawn a little smaller than that world, so a radius of 0.6 × side fills about 92%). */
export function fitZoom(side: number, fill = 0.92): number {
  const radius = Math.max(120, side) * 0.6 * (fill / 0.92)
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

/** The box around some sites, with a little air: [[west, south], [east, north]]. */
export function sitesBox(aois: Aoi[]): [[number, number], [number, number]] | null {
  const c = aois.map((a) => a.center).filter((x): x is [number, number] => !!x)
  if (!c.length) return null
  const lat = c.map((x) => x[0])
  const lon = c.map((x) => x[1])
  return [
    [Math.min(...lon), Math.min(...lat)],
    [Math.max(...lon), Math.max(...lat)],
  ]
}

const EARTH: [number, number] = [74, 16]
/** Deep enough to see a site's fields and roads; beyond it Esri has no imagery for much of rural India and draws
 *  grey "Map data not yet available" tiles. */
const MAX_ZOOM = 15
const PAPER = '#fbfbf9'
const INK = '#171815'
const OCHRE = '#e3a93a'

/** The Earth by day with the sites as dots, drawn as in the page's key: ink = validation, white = training, ochre = a
 *  live area. `flat`: a map fitted to the sites (Home). Otherwise a globe to turn, zoom into and draw a box on (Any area). */
export function GlobeMap({
  aois,
  selected,
  onSelect,
  flat = false,
  label,
  fill = 0.9,
  drawing = false,
  box,
  boxOk = true,
  onBox,
  focusBox,
  cooperative = true,
}: {
  aois: Aoi[]
  selected?: string
  onSelect: (aoi: string) => void
  flat?: boolean
  /** says what the map shows, for a screen reader */
  label: string
  /** Share of the frame the globe's diameter fills at first. */
  fill?: number
  /** Box-drawing mode: a drag draws a box instead of turning the globe. */
  drawing?: boolean
  /** The box to show, [west, south, east, north]. */
  box?: BBox | null
  /** false: draw the box in red (too small, too big). */
  boxOk?: boolean
  onBox?: (b: BBox) => void
  /** Fly to this box whenever it changes (a typed centre point, a picked live area). */
  focusBox?: BBox | null
  /** false on a page that is a map tool: a plain scroll zooms (elsewhere it scrolls the page). */
  cooperative?: boolean
}) {
  const el = useRef<HTMLDivElement>(null)
  const map = useRef<MapLibreMap | null>(null)
  const ready = useRef(false)
  // work that waits for the dots layer (data, selection); flushed once the style is in, not when every tile is
  const pending = useRef<(() => void)[]>([])
  const whenReady = (fn: () => void) => (ready.current ? fn() : pending.current.push(fn))
  const tip = useTooltip()
  const [away, setAway] = useState(false) // zoomed in past the first view: offer the way back
  const [failed, setFailed] = useState(false)
  const [blank, setBlank] = useState(false) // the basemap's tiles do not arrive (no internet): say why the ground is empty
  const cb = useRef({ onSelect, aois, drawing, onBox, box })
  cb.current = { onSelect, aois, drawing, onBox, box }

  const home = (m: MapLibreMap, duration: number) => {
    const all = sitesBox(cb.current.aois.filter((a) => a.split !== 'live'))
    if (flat && all) m.fitBounds(all, { padding: { top: 34, bottom: 54, left: 44, right: 44 }, maxZoom: 6, duration, essential: true })
    else {
      const side = Math.min(m.getContainer().clientHeight, m.getContainer().clientWidth)
      m.easeTo({ center: EARTH, zoom: fitZoom(side, fill), duration, essential: true })
    }
  }

  useEffect(() => {
    if (!el.current) return
    let m: MapLibreMap
    try {
      m = new MapLibreMap({
        container: el.current,
        style: {
          version: 8,
          projection: { type: flat ? 'mercator' : 'globe' },
          sources: { day: ESRI_IMAGERY },
          layers: [
            { id: 'ground', type: 'background', paint: { 'background-color': '#26323c' } },
            { id: 'day', type: 'raster', source: 'day', paint: { 'raster-fade-duration': 250, 'raster-saturation': -0.2 } },
          ],
        },
        center: EARTH,
        zoom: 3,
        maxZoom: MAX_ZOOM,
        attributionControl: false, // credited in the print's margin
        cooperativeGestures: cooperative,
        maxPitch: 0,
        dragRotate: false,
        renderWorldCopies: false,
        locale: { 'Map.Title': label },
      })
    } catch {
      setFailed(true) // no WebGL: the page still works from the site list
      return
    }
    m.touchZoomRotate.disableRotation()
    map.current = m
    home(m, 0)
    const base = m.getZoom()
    let touched = false
    m.on('movestart', (e) => {
      if ((e as { originalEvent?: unknown }).originalEvent) touched = true
    })
    // the dots go on as soon as the style is in: 'load' also waits for every tile, and one slow tile would hold them back
    const setup = () => {
      if (ready.current || !m.isStyleLoaded()) return
      ready.current = true
      // a drawn box, under the dots
      m.addSource('box', { type: 'geojson', data: boxGeojson(null) })
      m.addLayer({ id: 'box-fill', type: 'fill', source: 'box', paint: { 'fill-color': PAPER, 'fill-opacity': 0.18 } })
      m.addLayer({ id: 'box-edge', type: 'line', source: 'box', paint: { 'line-color': INK, 'line-width': 5, 'line-opacity': 0.55 } })
      m.addLayer({ id: 'box-line', type: 'line', source: 'box', paint: { 'line-color': PAPER, 'line-width': 2.5 } })
      m.addSource('aois', { type: 'geojson', data: geojson(cb.current.aois) })
      const live: ExpressionSpecification = ['==', ['get', 'split'], 'live']
      const val: ExpressionSpecification = ['==', ['get', 'split'], 'val']
      m.addLayer({
        id: 'aoi-selected',
        type: 'circle',
        source: 'aois',
        filter: ['==', ['get', 'aoi'], ''],
        paint: { 'circle-radius': 15, 'circle-color': PAPER, 'circle-opacity': 0.28, 'circle-stroke-width': 2.5, 'circle-stroke-color': PAPER },
      })
      m.addLayer({
        id: 'aoi-dot',
        type: 'circle',
        source: 'aois',
        paint: {
          'circle-radius': ['case', val, 7, 5.5],
          'circle-color': ['case', live, OCHRE, val, INK, PAPER],
          'circle-stroke-width': ['case', val, 2.5, 2],
          'circle-stroke-color': ['case', val, PAPER, INK],
        },
      })
      // a wider, unseen target for the pointer and the finger
      m.addLayer({ id: 'aoi-hit', type: 'circle', source: 'aois', paint: { 'circle-radius': 16, 'circle-opacity': 0 } })
      m.on('mouseenter', 'aoi-hit', () => {
        if (!cb.current.drawing) m.getCanvas().style.cursor = 'pointer'
      })
      m.on('mouseleave', 'aoi-hit', () => {
        m.getCanvas().style.cursor = cb.current.drawing ? 'crosshair' : ''
        tip.hide()
      })
      m.on('mousemove', 'aoi-hit', (e: MapLayerMouseEvent) => {
        const a = cb.current.aois.find((x) => x.aoi === e.features?.[0]?.properties?.aoi)
        if (!a || cb.current.drawing) return
        tip.show(
          e.originalEvent,
          <TipRows
            title={prettyAoi(a.aoi)}
            rows={[
              ['Split', splitName(a.split)],
              ['Dates', String(a.dates.length)],
            ]}
          />,
        )
      })
      m.on('click', 'aoi-hit', (e: MapLayerMouseEvent) => {
        const a = e.features?.[0]?.properties?.aoi
        if (a && !cb.current.drawing) cb.current.onSelect(String(a))
      })
      const queued = pending.current
      pending.current = []
      queued.forEach((fn) => fn())
    }
    m.once('style.load', setup)
    m.once('load', setup)
    let misses = 0 // in a row: one slow tile is no reason for a note
    m.on('error', (e) => {
      if ((e as { sourceId?: string }).sourceId !== 'day') console.error(e.error)
      else if (++misses === 3) setBlank(true)
    })
    m.on('sourcedata', (e) => {
      if (e.sourceId !== 'day' || !e.tile) return
      misses = 0
      setBlank(false)
    })
    m.on('zoomend', () => setAway(m.getZoom() > base + 0.6))
    m.on('resize', () => !touched && m.getZoom() <= base + 0.6 && home(m, 0))
    // box drawing: press, drag, release, with a mouse or one finger; the globe does not turn meanwhile
    let start: [number, number] | null = null
    const showBox = (b: BBox | null) => (m.getSource('box') as GeoJSONSource | undefined)?.setData(boxGeojson(b))
    const drag = (e: MapMouseEvent | MapTouchEvent) => {
      if (start) showBox(boxFrom(start, [e.lngLat.lng, e.lngLat.lat]))
    }
    const release = (e: MapMouseEvent | MapTouchEvent) => {
      if (!start) return
      const b = boxFrom(start, [e.lngLat.lng, e.lngLat.lat])
      start = null
      m.dragPan.enable()
      if (b[2] > b[0] && b[3] > b[1]) cb.current.onBox?.(b)
    }
    m.on('mousedown', (e: MapMouseEvent) => {
      if (!cb.current.drawing || e.originalEvent.button !== 0) return
      e.preventDefault()
      start = [e.lngLat.lng, e.lngLat.lat]
      m.dragPan.disable()
    })
    m.on('mousemove', drag)
    m.on('mouseup', release)
    m.on('touchstart', (e: MapTouchEvent) => {
      if (!cb.current.drawing) return
      const one = e.originalEvent.touches.length === 1 // two fingers zoom, as always
      start = one ? [e.lngLat.lng, e.lngLat.lat] : null
      if (one) e.preventDefault() // keeps the globe still; turning dragPan off would let the page scroll away instead
      else showBox(cb.current.box ?? null)
    })
    m.on('touchmove', drag)
    m.on('touchend', release)
    m.on('touchcancel', () => {
      start = null
      showBox(cb.current.box ?? null)
    })
    // released outside the map: drop the half-drawn box and give the globe back its drag
    const cancel = () => {
      if (!start) return
      start = null
      m.dragPan.enable()
    }
    window.addEventListener('mouseup', cancel)
    return () => {
      window.removeEventListener('mouseup', cancel)
      tip.hide()
      m.remove()
      map.current = null
      ready.current = false
      pending.current = []
    }
    // the map is created once; data and state are applied by the effects below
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
    if (!m) return
    whenReady(() => m.setFilter('aoi-selected', ['==', ['get', 'aoi'], selected ?? '']))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selected])

  useEffect(() => {
    const m = map.current
    if (!m) return
    whenReady(() => {
      ;(m.getSource('box') as GeoJSONSource | undefined)?.setData(boxGeojson(box))
      m.setPaintProperty('box-line', 'line-color', boxOk ? PAPER : '#ff8f86')
      m.setPaintProperty('box-fill', 'fill-color', boxOk ? PAPER : '#ff8f86')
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
    whenReady(() => m.fitBounds([[w, s], [e, n]], { padding: 80, maxZoom: 14, duration: still() ? 0 : 1600, essential: true }))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [focusBox])

  return (
    <>
      <div ref={el} className="map" role="region" aria-label={label} />
      {failed && <p className="map-off">The map needs WebGL, which is off in this browser. The list beside it opens the same sites.</p>}
      {blank && !failed && <p className="map-note">No basemap: its pictures come from the internet.</p>}
      {!failed && (
        <ZoomButtons
          onZoom={(by) => map.current?.easeTo({ zoom: map.current.getZoom() + by, duration: still() ? 0 : 260, essential: true })}
          onReset={() => map.current && home(map.current, still() ? 0 : 700)}
          away={away}
          whole={flat ? 'Show all sites' : 'Show the whole Earth'}
        />
      )}
    </>
  )
}
