import { ChevronsLeftRight } from 'lucide-react'
import { useRef, useState, type KeyboardEvent, type ReactNode, type RefObject } from 'react'

/** Keyboard model of a swipe divider (percent of the width): arrows move 5, shift+arrows 1, Home/End jump to the edges. */
export function nextSwipePos(pos: number, key: string, shift = false): number | null {
  const step = shift ? 1 : 5
  if (key === 'ArrowLeft' || key === 'ArrowDown') return Math.max(0, pos - step)
  if (key === 'ArrowRight' || key === 'ArrowUp') return Math.min(100, pos + step)
  if (key === 'Home') return 0
  if (key === 'End') return 100
  return null
}

/** Divider position from a pointer x inside a box. */
export function posFromPointer(clientX: number, left: number, width: number): number {
  if (width <= 0) return 50
  return Math.max(0, Math.min(100, ((clientX - left) / width) * 100))
}

/** The draggable, keyboard-operable divider shared by the image swipe and the map swipe. */
export function SwipeHandle({
  pos,
  setPos,
  box,
  label,
}: {
  pos: number
  setPos: (p: number) => void
  box: RefObject<HTMLDivElement | null>
  label: string
}) {
  const drag = useRef(false)
  const move = (x: number) => {
    const b = box.current?.getBoundingClientRect()
    if (b) setPos(posFromPointer(x, b.left, b.width))
  }
  return (
    <div className="swipe-handle" style={{ left: `${pos}%` }}>
      <div
        className="swipe-knob"
        role="slider"
        tabIndex={0}
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(pos)}
        aria-valuetext={`${Math.round(pos)}% of the width shows the left image`}
        onPointerDown={(e) => {
          drag.current = true
          e.currentTarget.setPointerCapture?.(e.pointerId)
          e.preventDefault()
        }}
        onPointerMove={(e) => drag.current && move(e.clientX)}
        onPointerUp={() => (drag.current = false)}
        onPointerCancel={() => (drag.current = false)}
        onKeyDown={(e: KeyboardEvent) => {
          const p = nextSwipePos(pos, e.key, e.shiftKey)
          if (p === null) return
          e.preventDefault()
          setPos(p)
        }}
      >
        <ChevronsLeftRight size={20} aria-hidden />
      </div>
    </div>
  )
}

/** Before/after swipe of two aligned scene images. Drag anywhere on the image, or focus the handle and use the arrows. */
export function Swipe({ before, after, beforeLabel, afterLabel, children }: { before: string; after: string; beforeLabel: string; afterLabel: string; children?: ReactNode }) {
  const [pos, setPos] = useState(50)
  const box = useRef<HTMLDivElement>(null)
  const drag = useRef(false)
  const move = (x: number) => {
    const b = box.current?.getBoundingClientRect()
    if (b) setPos(posFromPointer(x, b.left, b.width))
  }
  return (
    <div
      ref={box}
      className="swipe"
      onPointerDown={(e) => {
        drag.current = true
        ;(e.target as Element).setPointerCapture?.(e.pointerId)
        move(e.clientX)
      }}
      onPointerMove={(e) => drag.current && move(e.clientX)}
      onPointerUp={() => (drag.current = false)}
      onPointerCancel={() => (drag.current = false)}
    >
      {/* keyed by source: a reused <img> keeps drawing its old picture, under the new label, until the next one is in */}
      <img key={`a ${after}`} src={after} alt={`Right: ${afterLabel}`} />
      <img key={`b ${before}`} src={before} alt={`Left: ${beforeLabel}`} style={{ clipPath: `inset(0 ${100 - pos}% 0 0)` }} />
      <span className="map-tag left">{beforeLabel}</span>
      <span className="map-tag right">{afterLabel}</span>
      <SwipeHandle pos={pos} setPos={setPos} box={box} label="Before / after divider" />
      {children}
    </div>
  )
}
