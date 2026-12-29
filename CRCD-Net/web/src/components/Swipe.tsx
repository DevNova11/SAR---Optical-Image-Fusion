import { ChevronsLeftRight } from 'lucide-react'
import { useRef, type KeyboardEvent, type RefObject } from 'react'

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

/** The divider between two pictures: drag it, or focus it and use the arrow keys. */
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
    <div
      className="swipe-handle"
      style={{ left: `${pos}%` }}
      onPointerDown={(e) => {
        drag.current = true
        e.currentTarget.setPointerCapture?.(e.pointerId)
      }}
      onPointerMove={(e) => drag.current && move(e.clientX)}
      onPointerUp={() => (drag.current = false)}
      onPointerCancel={() => (drag.current = false)}
    >
      <div
        className="swipe-knob"
        role="slider"
        tabIndex={0}
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(pos)}
        aria-valuetext={`${Math.round(pos)}% of the width shows the left picture`}
        onKeyDown={(e: KeyboardEvent) => {
          const p = nextSwipePos(pos, e.key, e.shiftKey)
          if (p === null) return
          e.preventDefault()
          setPos(p)
        }}
      >
        <ChevronsLeftRight size={20} strokeWidth={2.2} aria-hidden />
      </div>
    </div>
  )
}
