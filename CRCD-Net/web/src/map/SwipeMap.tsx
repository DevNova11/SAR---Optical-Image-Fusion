import { useRef, useState, type ReactNode } from 'react'
import { SwipeHandle } from '../components/Swipe'
import { useLate } from '../components/ui'
import type { Bounds } from '../lib/api'
import { overlayLabel, type OverlayState } from './overlay'
import { SceneMap, type MapPicture } from './SceneMap'

/** Names a side of the divider, and says when the picture it names is not in yet. */
function SideTag({ side, label, state }: { side: 'left' | 'right'; label: string; state: OverlayState }) {
  const late = useLate(state === 'loading', 300) // a quick change is not worth a word
  return <span className={`tag ${side}`}>{overlayLabel(label, state === 'loading' && !late ? 'ready' : state)}</span>
}

/** A scene with a divider: `left` on one side, `right` on the other. Without `right` it is one whole picture. */
export function SwipeMap({
  bounds,
  scene,
  left,
  right,
  opacity,
  label,
  strip,
  legend,
  className,
}: {
  bounds: Bounds | null
  scene: string
  left: MapPicture
  right?: MapPicture | null
  opacity?: number
  label: string
  strip: ReactNode
  /** what the colours of the picture mean, as a key in the corner of the map */
  legend?: ReactNode
  className?: string
}) {
  const [pos, setPos] = useState(50)
  const [states, setStates] = useState<OverlayState[]>(['ready', 'ready'])
  const box = useRef<HTMLDivElement>(null)
  const report = (i: number, s: OverlayState) => setStates((was) => (was[i] === s ? was : was.map((x, j) => (j === i ? s : x))))
  const sides: MapPicture[] = right
    ? [
        { ...left, label: `Left: ${left.label}` },
        { ...right, label: `Right: ${right.label}`, clip: `inset(0 0 0 ${pos}%)` },
      ]
    : [left]
  return (
    <SceneMap bounds={bounds} scene={scene} pictures={sides} opacity={opacity} label={label} strip={strip} className={className} frame={box} onPicture={report}>
      {legend && <div className="map-key">{legend}</div>}
      {right && (
        <>
          <SideTag side="left" label={left.label} state={states[0]} />
          <SideTag side="right" label={right.label} state={states[1]} />
          <SwipeHandle pos={pos} setPos={setPos} box={box} label="Divider between the left and right picture" />
        </>
      )}
    </SceneMap>
  )
}
