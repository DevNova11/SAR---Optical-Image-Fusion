import type { ExpressionSpecification, StyleSpecification } from '@maplibre/maplibre-gl-style-spec'
import { LngLatBounds, Map as MapLibreMap, NavigationControl, type GeoJSONSource, type MapLayerMouseEvent } from 'maplibre-gl'
import { useEffect, useRef } from 'react'
import { TipRows, useTooltip } from '../components/Tooltip'
import type { Aoi } from '../lib/api'
import { SPLIT_COLORS } from '../lib/colors'
import { fmtLat, fmtLon, prettyAoi } from '../lib/format'
import { useTheme, type Theme } from '../lib/theme'
import { ESRI_IMAGERY } from './tiles'

// India and the Gulf: where every site is. Used until the sites themselves arrive.
const REGION: [[number, number], [number, number]] = [
  [50, 6],
  [92, 32],
]

const STYLE: StyleSpecification = {
  version: 8,
  sources: { day: ESRI_IMAGERY },
  layers: [
    { id: 'bg', type: 'background', paint: { 'background-color': '#e8e8ed' } },
    { id: 'day', type: 'raster', source: 'day', paint: { 'raster-fade-duration': 200 } },
  ],
}

function geojson(aois: Aoi[]): GeoJSON.FeatureCollection<GeoJSON.Point> {
  return {
    type: 'FeatureCollection',
    features: aois
      .filter((a) => a.center)
      .map((a) => ({ type: 'Feature', id: a.aoi, properties: { aoi: a.aoi, split: a.split }, geometry: { type: 'Point', coordinates: [a.center![1], a.center![0]] } })),
  }
}

const splitColor = (theme: Theme): ExpressionSpecification => {
  const c = SPLIT_COLORS[theme]
  return ['match', ['get', 'split'], 'train', c.train, 'val', c.val, 'live', c.live, c.unassigned]
}

/** A flat map of the study area with one dot per site (split-coloured); click a dot to select its site. */
export function SitesMap({ aois, selected, onSelect }: { aois: Aoi[]; selected?: string; onSelect: (aoi: string) => void }) {
  const theme = useTheme()
  const el = useRef<HTMLDivElement>(null)
  const map = useRef<MapLibreMap | null>(null)
  const ready = useRef(false)
  const tip = useTooltip()
  const cb = useRef({ onSelect, aois, tip, theme })
  cb.current = { onSelect, aois, tip, theme }

  const fit = (m: MapLibreMap, list: Aoi[]) => {
    const pts = list.filter((a) => a.center)
    if (!pts.length) return
    const b = new LngLatBounds()
    for (const a of pts) b.extend([a.center![1], a.center![0]])
    m.fitBounds(b, { padding: 44, duration: 0, maxZoom: 6 })
  }

  useEffect(() => {
    if (!el.current) return
    let m: MapLibreMap
    try {
      m = new MapLibreMap({ container: el.current, style: STYLE, bounds: REGION, attributionControl: { compact: true }, maxPitch: 0, dragRotate: false, renderWorldCopies: false })
    } catch {
      return // no WebGL: the site list below still works
    }
    m.touchZoomRotate.disableRotation()
    m.addControl(new NavigationControl({ showCompass: false }), 'bottom-right')
    map.current = m
    const init = () => {
      if (ready.current) return
      ready.current = true
      m.addSource('aois', { type: 'geojson', data: geojson(cb.current.aois) })
      m.addLayer({ id: 'aoi-dot', type: 'circle', source: 'aois', paint: { 'circle-radius': 7, 'circle-color': splitColor(cb.current.theme), 'circle-stroke-width': 2, 'circle-stroke-color': '#ffffff' } })
      m.addLayer({
        id: 'aoi-selected',
        type: 'circle',
        source: 'aois',
        filter: ['==', ['get', 'aoi'], ''],
        paint: { 'circle-radius': 13, 'circle-opacity': 0, 'circle-stroke-width': 3, 'circle-stroke-color': '#121417' },
      })
      fit(m, cb.current.aois)
      m.on('mouseenter', 'aoi-dot', () => (m.getCanvas().style.cursor = 'pointer'))
      m.on('mouseleave', 'aoi-dot', () => {
        m.getCanvas().style.cursor = ''
        cb.current.tip.hide()
      })
      m.on('mousemove', 'aoi-dot', (e: MapLayerMouseEvent) => {
        const a = cb.current.aois.find((x) => x.aoi === e.features?.[0]?.properties?.aoi)
        if (!a) return
        cb.current.tip.show(e.originalEvent, (
          <TipRows
            title={prettyAoi(a.aoi)}
            rows={[
              ['Split', a.split === 'val' ? 'validation' : a.split === 'train' ? 'training' : a.split],
              ['Position', `${fmtLat(a.center?.[0])} ${fmtLon(a.center?.[1])}`],
              ['Dates', String(a.dates.length)],
            ]}
          />
        ))
      })
      m.on('click', 'aoi-dot', (e: MapLayerMouseEvent) => {
        const a = e.features?.[0]?.properties?.aoi
        if (a) cb.current.onSelect(String(a))
      })
    }
    m.once('style.load', init)
    m.once('load', init)
    return () => {
      m.remove()
      map.current = null
      ready.current = false
    }
  }, [])

  useEffect(() => {
    const m = map.current
    if (!m || !ready.current) return
    m.setPaintProperty('aoi-dot', 'circle-color', splitColor(theme))
    m.setPaintProperty('day', 'raster-brightness-max', theme === 'dark' ? 0.85 : 1)
  }, [theme])

  useEffect(() => {
    const m = map.current
    if (!m || !ready.current) return
    ;(m.getSource('aois') as GeoJSONSource | undefined)?.setData(geojson(aois))
    fit(m, aois)
  }, [aois])

  useEffect(() => {
    const m = map.current
    if (!m || !ready.current) return
    m.setFilter('aoi-selected', ['==', ['get', 'aoi'], selected ?? ''])
  }, [selected])

  return (
    <>
      <div ref={el} className="map" role="region" aria-label="Map of the training and validation sites in India and the Gulf" />
      {tip.node}
    </>
  )
}
