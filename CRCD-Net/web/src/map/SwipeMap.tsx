import { ChevronDown } from 'lucide-react'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { SwipeHandle } from '../components/Swipe'
import { useLate } from '../components/ui'
import type { Bounds } from '../lib/api'
import type { Spot } from '../lib/spot'
import { still } from '../lib/view'
import { overlayLabel, type OverlayState } from './overlay'
import { SceneMap, type MapPicture } from './SceneMap'

/** The pictures the left side may show, in named groups. */
export interface LeftChoice {
  value: string
  groups: { label: string; items: { id: string; label: string }[] }[]
  onChange: (id: string) => void
}

/** Names a side of the divider, and says when the picture it names is not in yet. With a `choice` the tag is also where
 *  another picture is put on that side: a real select lies over it, unseen, so it opens and moves as selects do. */
function SideTag({ side, label, state, off, choice }: { side: 'left' | 'right'; label: string; state: OverlayState; off: boolean; choice?: LeftChoice }) {
  const late = useLate(state === 'loading', 300) // a quick change is not worth a word
  const text = overlayLabel(label, state === 'loading' && !late ? 'ready' : state)
  if (!choice) return <span className={`tag ${side}${off ? ' off' : ''}`}>{text}</span>
  return (
    <span className={`tag ${side} choose${off ? ' off' : ''}`}>
      <span aria-hidden>{text}</span>
      <ChevronDown size={15} strokeWidth={2.4} aria-hidden />
      <select aria-label="Picture on the left" title="Choose another picture for this side" value={choice.value} onChange={(e) => choice.onChange(e.target.value)}>
        {choice.groups.map((g) => (
          <optgroup key={g.label} label={g.label}>
            {g.items.map((x) => (
              <option key={x.id} value={x.id}>
                {x.label}
              </option>
            ))}
          </optgroup>
        ))}
      </select>
    </span>
  )
}

const TURN = 700 // ms per picture while they take turns: the eye catches what jumps, and it stays under three flashes a second
const TURN_CALM = 1600 // for visitors who asked for less motion

/** A scene with a divider: `left` on one side, `right` on the other. Or the two in turn, whole, as in a blink comparator:
 *  what differs jumps. Without `right` it is one whole picture. */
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
  leftChoice,
  spot,
  under,
}: {
  bounds: Bounds | null
  scene: string
  left: MapPicture
  right?: MapPicture | null
  /** an image under a single picture that is partly clear; it is shown greyed */
  under?: Omit<MapPicture, 'dim'> | null
  opacity?: number
  label: string
  strip: ReactNode
  /** what the colours of the picture mean */
  legend?: ReactNode
  className?: string
  leftChoice?: LeftChoice
  /** what the maps say at the place under the pointer */
  spot?: Spot
}) {
  const [pos, setPos] = useState(50)
  const [turn, setTurn] = useState<'left' | 'right' | null>(null) // whose turn it is; null: the divider
  const blinking = turn !== null
  useEffect(() => {
    if (!blinking) return
    const id = setInterval(() => setTurn((t) => (t === 'left' ? 'right' : 'left')), still() ? TURN_CALM : TURN)
    return () => clearInterval(id)
  }, [blinking])
  const alone = !right
  useEffect(() => {
    if (alone) setTurn(null)
  }, [alone])
  const [states, setStates] = useState<OverlayState[]>(['ready', 'ready'])
  const box = useRef<HTMLDivElement>(null)
  const report = (i: number, s: OverlayState) => setStates((was) => (was[i] === s ? was : was.map((x, j) => (j === i ? s : x))))
  const sides: MapPicture[] = right
    ? [
        { ...left, label: `Left: ${left.label}` },
        { ...right, label: `Right: ${right.label}`, clip: `inset(0 0 0 ${blinking ? (turn === 'right' ? 0 : 100) : pos}%)` },
      ]
    : under
      ? [{ ...under, dim: true }, left]
      : [left]
  return (
    <SceneMap bounds={bounds} scene={scene} pictures={sides} opacity={opacity} label={label} strip={strip} className={className} frame={box} onPicture={report} spot={spot} legend={legend}>
      {right && (
        <>
          <SideTag side="left" label={left.label} state={states[0]} off={turn === 'right'} choice={leftChoice} />
          <SideTag side="right" label={right.label} state={states[1]} off={turn === 'left'} />
          {!blinking && <SwipeHandle pos={pos} setPos={setPos} box={box} label="Divider between the left and right picture" />}
          <button
            type="button"
            className="map-blink"
            aria-pressed={blinking}
            title={blinking ? 'Back to the divider' : 'Show the two pictures in turn: what differs jumps'}
            onClick={() => setTurn(blinking ? null : 'left')}
          >
            Blink
          </button>
        </>
      )}
    </SceneMap>
  )
}
