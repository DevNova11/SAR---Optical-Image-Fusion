import type { StyleSpecification } from '@maplibre/maplibre-gl-style-spec'
import { Map as MapLibreMap, NavigationControl, ScaleControl, type GeoJSONSource, type ImageSource } from 'maplibre-gl'
import './setup' // the worker URL, set once before the first map (kept out of the main bundle)
import { useEffect, useRef, useState } from 'react'
import type { Bounds } from '../lib/api'
import { useTheme } from '../lib/theme'
import { watchOverlay, type OverlayState } from './overlay'
import { boundsPolygon, ESRI_IMAGERY, imageCoords } from './tiles'

const REDUCED = typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

const BASE: StyleSpecification = {
  version: 8,
  sources: { imagery: ESRI_IMAGERY },
  layers: [
    { id: 'bg', type: 'background', paint: { 'background-color': '#0c0c0e' } },
    { id: 'imagery', type: 'raster', source: 'imagery', paint: { 'raster-fade-duration': 200 } },
  ],
}

/** Satellite basemap with one server-rendered PNG laid over the scene extent (nearest-neighbour: true pixels).
 *  The overlay is placed on the scene's WGS84 bounding box; for a ~4 km UTM scene the skew is under a pixel. */
export interface MapControls {
  nav?: boolean
  scale?: boolean
  attribution?: boolean
}

export function SceneMap({
  bounds,
  overlay,
  opacity = 0.9,
  label,
  fit = true,
  controls = { nav: true, scale: true, attribution: true },
  onMap,
  onOverlay,
  style,
}: {
  bounds: Bounds | null
  overlay: string | null
  opacity?: number
  label: string
  /** fly to the scene extent when it changes (a follower map in a swipe leaves this to its leader) */
  fit?: boolean
  controls?: MapControls
  /** the MapLibre instance once created, and null when it is removed */
  onMap?: (m: MapLibreMap | null) => void
  /** whether the picture named by `overlay` is the one on show (it is hidden until it is in) */
  onOverlay?: (s: OverlayState) => void
  style?: React.CSSProperties
}) {
  const theme = useTheme()
  const el = useRef<HTMLDivElement>(null)
  const map = useRef<MapLibreMap | null>(null)
  const [loaded, setLoaded] = useState(false)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    if (!el.current) return
    let m: MapLibreMap
    try {
      m = new MapLibreMap({
        container: el.current,
        style: BASE,
        center: bounds ? [(bounds[1] + bounds[3]) / 2, (bounds[0] + bounds[2]) / 2] : [78, 17],
        zoom: bounds ? 12 : 4,
        attributionControl: controls.attribution === false ? false : { compact: true },
        maxPitch: 0,
        dragRotate: false,
        // the wheel scrolls the page; Ctrl + wheel (or two fingers) zooms, as on the Home globe
        cooperativeGestures: true,
      })
    } catch {
      setFailed(true)
      return
    }
    m.touchZoomRotate.disableRotation()
    if (controls.nav !== false) m.addControl(new NavigationControl({ showCompass: false }), 'bottom-right')
    if (controls.scale !== false) m.addControl(new ScaleControl({ unit: 'metric' }), 'bottom-left')
    // Ready once the style is in. 'load' alone also waits for every basemap tile, so a single stalled imagery tile
    // used to hold back the scene overlay, its outline and the zoom to the scene.
    const ready = () => setLoaded(true)
    m.once('style.load', ready)
    m.once('load', ready)
    map.current = m
    onMap?.(m)
    return () => {
      onMap?.(null)
      m.remove()
      map.current = null
      setLoaded(false)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    const m = map.current
    if (!m || !loaded) return
    m.setPaintProperty('imagery', 'raster-brightness-max', theme === 'dark' ? 0.78 : 1)
    m.setPaintProperty('imagery', 'raster-saturation', theme === 'dark' ? -0.2 : 0)
  }, [theme, loaded])

  // extent outline + camera
  useEffect(() => {
    const m = map.current
    if (!m || !loaded || !bounds) return
    const data = boundsPolygon(bounds)
    const src = m.getSource('extent') as GeoJSONSource | undefined
    if (src) src.setData(data)
    else {
      m.addSource('extent', { type: 'geojson', data })
      m.addLayer({ id: 'extent', type: 'line', source: 'extent', paint: { 'line-color': '#ffffff', 'line-width': 1.5, 'line-opacity': 0.9 } })
    }
    if (!fit) return
    m.fitBounds(
      [
        [bounds[1], bounds[0]],
        [bounds[3], bounds[2]],
      ],
      { padding: 40, duration: REDUCED ? 0 : 900, essential: false, maxZoom: 15.5 },
    )
  }, [bounds, loaded, fit])

  const cb = useRef({ onOverlay, opacity })
  useEffect(() => {
    cb.current = { onOverlay, opacity }
  })

  // the overlay image: only a new picture (or place) loads one, never a change of opacity
  useEffect(() => {
    const m = map.current
    if (!m || !loaded) return
    const show = (s: OverlayState) => {
      // a removed map has no style left to change
      if (map.current === m && m.getLayer('overlay')) m.setLayoutProperty('overlay', 'visibility', s === 'ready' ? 'visible' : 'none')
      cb.current.onOverlay?.(s)
    }
    const src = m.getSource('overlay') as ImageSource | undefined
    if (!overlay || !bounds) {
      if (m.getLayer('overlay')) m.setLayoutProperty('overlay', 'visibility', 'none')
      cb.current.onOverlay?.('ready') // nothing to wait for
      return
    }
    const coordinates = imageCoords(bounds)
    if (src) return watchOverlay(src, () => void src.updateImage({ url: overlay, coordinates }), show)
    else {
      m.addSource('overlay', { type: 'image', url: overlay, coordinates })
      m.addLayer(
        { id: 'overlay', type: 'raster', source: 'overlay', paint: { 'raster-resampling': 'nearest', 'raster-fade-duration': 250, 'raster-opacity': cb.current.opacity } },
        m.getLayer('extent') ? 'extent' : undefined,
      )
      return watchOverlay(m.getSource('overlay') as ImageSource, () => {}, show) // adding the source started the load
    }
  }, [overlay, bounds, loaded])

  useEffect(() => {
    const m = map.current
    if (m && loaded && m.getLayer('overlay')) m.setPaintProperty('overlay', 'raster-opacity', opacity)
  }, [opacity, loaded])

  return (
    <div ref={el} className="map" role="region" aria-label={label} style={style}>
      {failed && (
        <div className="row small muted" style={{ position: 'absolute', inset: 0, justifyContent: 'center', padding: 24, textAlign: 'center' }}>
          Map unavailable (WebGL is off). The image panels below show the same layers.
        </div>
      )}
    </div>
  )
}
