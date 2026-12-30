import { useEffect, useMemo, useSyncExternalStore, type ReactNode } from 'react'
import { createPortal } from 'react-dom'

/* One tooltip for the whole app. Its content lives outside React's tree of charts, so moving the pointer over a chart
   re-renders only the small box that follows it, never the chart. */
interface Tip {
  content: ReactNode
}
let tip: Tip | null = null
let mark: Element | null = null // what the tip belongs to
let box: HTMLDivElement | null = null
let at = { x: 0, y: 0 }
const listeners = new Set<() => void>()
const emit = () => listeners.forEach((f) => f())

function move(x: number, y: number) {
  at = { x, y }
  if (!box) return
  const w = box.offsetWidth
  const h = box.offsetHeight
  const left = Math.max(8, Math.min(x + 16, window.innerWidth - w - 8))
  const top = y + 18 + h > window.innerHeight ? Math.max(8, y - h - 14) : y + 18
  box.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
}

function show(e: { clientX: number; clientY: number; currentTarget?: unknown }, content: ReactNode) {
  tip = { content }
  mark = e.currentTarget instanceof Element ? e.currentTarget : null
  emit()
  move(e.clientX, e.clientY)
}

function hide() {
  if (!tip) return
  tip = null
  emit()
}

/** Handlers for a mark: `bind(content)` spreads on any SVG or HTML element. */
export function useTooltip() {
  return useMemo(
    () => ({
      show,
      hide,
      bind: (content: ReactNode) => ({
        onPointerEnter: (e: React.PointerEvent) => show(e, content),
        onPointerMove: (e: React.PointerEvent) => move(e.clientX, e.clientY),
        onPointerLeave: hide,
      }),
    }),
    [],
  )
}

/** Mounted once, in App. */
export function TooltipHost() {
  const t = useSyncExternalStore(
    (f) => {
      listeners.add(f)
      return () => listeners.delete(f)
    },
    () => tip,
  )
  // a mark can leave the page under a resting pointer, without a word: on the way back to another page, or in a fold
  // closed from the keyboard
  const open = !!t
  useEffect(() => {
    if (!open) return
    const watch = new MutationObserver(() => {
      if (mark && !mark.isConnected) hide()
    })
    watch.observe(document.body, { childList: true, subtree: true })
    return () => watch.disconnect()
  }, [open])
  if (!t) return null
  return createPortal(
    <div
      className="tooltip"
      role="tooltip"
      ref={(el) => {
        box = el
        if (el) move(at.x, at.y)
      }}
    >
      {t.content}
    </div>,
    document.body,
  )
}

export function TipRows({ title, rows }: { title?: ReactNode; rows: [ReactNode, ReactNode][] }) {
  return (
    <>
      {title && <div className="tip-title">{title}</div>}
      {rows.map(([k, v], i) => (
        <div className="tip-row" key={i}>
          <span>{k}</span>
          <b>{v}</b>
        </div>
      ))}
    </>
  )
}
