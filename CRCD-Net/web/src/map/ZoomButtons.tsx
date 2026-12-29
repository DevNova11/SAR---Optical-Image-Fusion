import { Maximize, Minus, Plus } from 'lucide-react'

/** Zoom in, zoom out and, once the view has moved, the way back: the same corner on every map. */
export function ZoomButtons({ onZoom, onReset, away, whole }: { onZoom: (by: 1 | -1) => void; onReset: () => void; away: boolean; whole: string }) {
  return (
    <div className="map-buttons" role="group" aria-label="Zoom">
      <button type="button" aria-label="Zoom in" title="Zoom in" onClick={() => onZoom(1)}>
        <Plus size={18} strokeWidth={2.2} aria-hidden />
      </button>
      <button type="button" aria-label="Zoom out" title="Zoom out" onClick={() => onZoom(-1)}>
        <Minus size={18} strokeWidth={2.2} aria-hidden />
      </button>
      {away && (
        <button type="button" aria-label={whole} title={whole} onClick={onReset}>
          <Maximize size={16} strokeWidth={2.2} aria-hidden />
        </button>
      )}
    </div>
  )
}
