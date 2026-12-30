import { useEffect, useRef, useState, type RefObject } from 'react'
import { still } from '../lib/view'
import { FadeImg } from './ImageTile'
import { SwipeHandle } from './Swipe'

/** where the divider comes to rest, in percent of the width */
const REST = 42
let opened = false // the opening is shown once per visit, not on every return to the page

/** Where the divider of the opening is after `ms`: the whole first picture for a moment, then across to its place. */
export function openingPos(ms: number): number {
  const k = Math.min(1, Math.max(0, (ms - 450) / 1250))
  return 100 + (REST - 100) * (k < 0.5 ? 4 * k ** 3 : 1 - (2 - 2 * k) ** 3 / 2)
}

/** Two pictures of one place in one frame, the right one uncovered up to a divider that can be dragged. It opens on the
 *  whole left picture and, once both are in, moves the divider to its place: that says what the right one is for and that
 *  the line can be moved. A touch ends it, and it does not happen for who asked for less motion. */
export function Uncover({
  left,
  right,
  box,
}: {
  left: { label: string; src: string; alt: string }
  right: { label: string; src: string; alt: string }
  /** the frame both pictures fill */
  box: RefObject<HTMLDivElement | null>
}) {
  const [pos, setPos] = useState(() => (opened || still() ? REST : 100))
  const [loaded, setLoaded] = useState([false, false])
  const done = useRef(pos === REST)
  const ready = loaded[0] && loaded[1]
  useEffect(() => {
    if (!ready || done.current) return
    let raf = 0
    let t0: number | null = null
    const step = (t: number) => {
      if (done.current) return
      t0 ??= t
      const p = openingPos(t - t0)
      setPos(p)
      if (p > REST) raf = requestAnimationFrame(step)
      else opened = done.current = true
    }
    raf = requestAnimationFrame(step)
    return () => cancelAnimationFrame(raf)
  }, [ready])
  const report = (i: number) => (s: string) => s !== 'loading' && setLoaded((was) => (was[i] ? was : was.map((x, j) => x || i === j)))
  const move = (p: number) => {
    opened = done.current = true
    setPos(p)
  }
  return (
    <>
      <FadeImg src={left.src} alt={left.alt} onState={report(0)} />
      <div className="uncover" style={{ clipPath: `inset(0 0 0 ${pos}%)` }}>
        <FadeImg src={right.src} alt={right.alt} onState={report(1)} />
      </div>
      <span className={`tag left${pos < 12 ? ' off' : ''}`}>{left.label}</span>
      <span className={`tag right${pos > 88 ? ' off' : ''}`}>{right.label}</span>
      <SwipeHandle pos={pos} setPos={move} box={box} label={`Divider between “${left.label}” and “${right.label}”`} />
    </>
  )
}
