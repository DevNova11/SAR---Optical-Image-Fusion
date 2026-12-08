import { useCallback, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'

interface Tip {
  x: number
  y: number
  content: ReactNode
}

/** Pointer-following tooltip. `bind(content)` returns handlers to spread on any SVG/HTML element. */
export function useTooltip() {
  const [tip, setTip] = useState<Tip | null>(null)
  const show = useCallback((e: { clientX: number; clientY: number }, content: ReactNode) => {
    setTip({ x: e.clientX, y: e.clientY, content })
  }, [])
  const hide = useCallback(() => setTip(null), [])
  const bind = useCallback(
    (content: ReactNode) => ({
      onPointerEnter: (e: React.PointerEvent) => show(e, content),
      onPointerMove: (e: React.PointerEvent) => show(e, content),
      onPointerLeave: hide,
    }),
    [show, hide],
  )
  const node =
    tip &&
    createPortal(
      <div
        className="tooltip"
        role="tooltip"
        style={{
          left: Math.min(tip.x + 14, window.innerWidth - 310),
          top: tip.y + 16 + 120 > window.innerHeight ? tip.y - 120 : tip.y + 16,
        }}
      >
        {tip.content}
      </div>,
      document.body,
    )
  return { show, hide, bind, node }
}

export function TipRows({ title, rows }: { title?: ReactNode; rows: [ReactNode, ReactNode][] }) {
  return (
    <>
      {title && <div className="t-title">{title}</div>}
      {rows.map(([k, v], i) => (
        <div className="t-row" key={i}>
          <span>{k}</span>
          <b>{v}</b>
        </div>
      ))}
    </>
  )
}
