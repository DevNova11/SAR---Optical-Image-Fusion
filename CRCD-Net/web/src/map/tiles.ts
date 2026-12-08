// Key-free raster tiles, each with its attribution (shown by MapLibre's attribution control).
import type { RasterSourceSpecification } from '@maplibre/maplibre-gl-style-spec'

export const ESRI_IMAGERY: RasterSourceSpecification = {
  type: 'raster',
  tiles: ['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'],
  tileSize: 256,
  maxzoom: 19,
  attribution:
    'Imagery © <a href="https://www.esri.com/" target="_blank" rel="noopener">Esri</a>, Maxar, Earthstar Geographics, GIS User Community',
}

// NASA GIBS, VIIRS Black Marble (night lights, 2016): public, no key. Native to zoom 8.
export const NIGHT_LIGHTS: RasterSourceSpecification = {
  type: 'raster',
  tiles: [
    'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png',
  ],
  tileSize: 256,
  maxzoom: 8,
  attribution:
    'Night lights: <a href="https://earthdata.nasa.gov/gibs" target="_blank" rel="noopener">NASA GIBS</a> / VIIRS Black Marble',
}

/** [[w, n], [e, n], [e, s], [w, s]] for a MapLibre image source, from (south, west, north, east). */
export function imageCoords(b: [number, number, number, number]): [[number, number], [number, number], [number, number], [number, number]] {
  const [s, w, n, e] = b
  return [
    [w, n],
    [e, n],
    [e, s],
    [w, s],
  ]
}

export function boundsPolygon(b: [number, number, number, number]): GeoJSON.Feature<GeoJSON.Polygon> {
  const c = imageCoords(b)
  return { type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: [[...c, c[0]]] } }
}
