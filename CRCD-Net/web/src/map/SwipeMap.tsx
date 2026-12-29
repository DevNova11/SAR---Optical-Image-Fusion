import type { Map as MapLibreMap } from 'maplibre-gl'
import { useCallback, useRef, useState } from 'react'
import { SwipeHandle } from '../components/Swipe'
import type { Bounds } from '../lib/api'
import { overlayLabel, type OverlayState } from './overlay'
import { SceneMap } from './SceneMap'

export interface SwipeSide {
  url: string | null
  label: string
}

/** Before/after swipe on the map itself: two maps with one camera. The right map sits on top, clipped at the
 *  divider; clipped-away regions pass the pointer to the left map, and either map's camera drives the other. */
export function SwipeMap({ bounds, left, right, opacity = 0.95, label }: { bounds: Bounds | null; left: SwipeSide; right: SwipeSide; opacity?: number; label: string }) {
  const [pos, setPos] = useState(50)
  const [leftState, setLeftState] = useState<OverlayState>('ready')
  const [rightState, setRightState] = useState<OverlayState>('ready')
  const box = useRef<HTMLDivElement>(null)
  const maps = useRef<[MapLibreMap | null, MapLibreMap | null]>([null, null])
  const syncing = useRef(false)

  const follow = useCallback((i: 0 | 1) => {
    const from = maps.current[i]
    const to = maps.current[i === 0 ? 1 : 0]
    if (!from || !to || syncing.current) return
    syncing.current = true
    to.jumpTo({ center: from.getCenter(), zoom: from.getZoom(), bearing: from.getBearing(), pitch: from.getPitch() })
    syncing.current = false
  }, [])

  const register = useCallback(
    (i: 0 | 1) => (m: MapLibreMap | null) => {
      maps.current[i] = m
      if (!m) return
      m.on('move', () => follow(i))
      const other = maps.current[i === 0 ? 1 : 0]
      if (other) follow(i === 0 ? 1 : 0) // a late map starts where the other one already is
    },
    [follow],
  )
  const onLeft = useCallback((m: MapLibreMap | null) => register(0)(m), [register])
  const onRight = useCallback((m: MapLibreMap | null) => register(1)(m), [register])

  return (
    <div ref={box} className="map-frame" role="group" aria-label={label}>
      <SceneMap bounds={bounds} overlay={left.url} opacity={opacity} label={`Left: ${left.label}`} fit controls={{ nav: false, scale: true, attribution: false }} onMap={onLeft} onOverlay={setLeftState} />
      <SceneMap
        bounds={bounds}
        overlay={right.url}
        opacity={opacity}
        label={`Right: ${right.label}`}
        fit={false}
        controls={{ nav: true, scale: false, attribution: false }}
        onMap={onRight}
        onOverlay={setRightState}
        style={{ clipPath: `inset(0 0 0 ${pos}%)` }}
      />
      <span className="map-tag left">{overlayLabel(left.label, leftState)}</span>
      <span className="map-tag right">{overlayLabel(right.label, rightState)}</span>
      {/* the credit sits on the frame: inside the clipped right-hand map it was cut off at the divider */}
      <span className="map-credit">
        Imagery ©{' '}
        <a href="https://www.esri.com/" target="_blank" rel="noopener">
          Esri
        </a>
        , Maxar, Earthstar Geographics, GIS User Community
      </span>
      <SwipeHandle pos={pos} setPos={setPos} box={box} label="Divider between the left and right map" />
    </div>
  )
}
