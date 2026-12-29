// A key-free raster basemap. Its credit is printed in the margin of every map (components/Print.tsx).
import type { RasterSourceSpecification } from '@maplibre/maplibre-gl-style-spec'

export const ESRI_IMAGERY: RasterSourceSpecification = {
  type: 'raster',
  tiles: ['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'],
  tileSize: 256,
  maxzoom: 19,
}
