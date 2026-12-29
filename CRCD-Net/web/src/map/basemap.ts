// The satellite basemap around a scene. In a chunk of its own: the scene's pictures are on screen before this loads.
import { Map as MapLibreMap } from 'maplibre-gl'
import type { Bounds } from '../lib/api'
import './setup'
import { ESRI_IMAGERY } from './tiles'

export function createBasemap(container: HTMLElement, bounds: Bounds, padding: number, label: string): MapLibreMap {
  const m = new MapLibreMap({
    container,
    style: {
      version: 8,
      sources: { imagery: ESRI_IMAGERY },
      layers: [
        { id: 'ground', type: 'background', paint: { 'background-color': '#6d6f67' } },
        // a little greyer and lighter than the scene on top, so the scene is what the eye goes to
        {
          id: 'imagery',
          type: 'raster',
          source: 'imagery',
          paint: { 'raster-fade-duration': 200, 'raster-saturation': -0.45, 'raster-contrast': -0.18, 'raster-brightness-min': 0.1 },
        },
      ],
    },
    bounds: [
      [bounds[1], bounds[0]],
      [bounds[3], bounds[2]],
    ],
    fitBoundsOptions: { padding, animate: false },
    maxZoom: 17,
    minZoom: 4,
    attributionControl: false, // credited in the print's margin
    maxPitch: 0,
    dragRotate: false,
    renderWorldCopies: false,
    // the wheel scrolls the page; Ctrl + wheel (or two fingers) zooms
    cooperativeGestures: true,
    locale: { 'Map.Title': label },
  })
  m.touchZoomRotate.disableRotation()
  m.keyboard.disableRotation()
  return m
}
