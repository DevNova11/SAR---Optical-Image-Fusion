// Scale bars and the fit of a scene in a frame. Pure, so it is unit-tested.
import type { Bounds } from './api'

const STEPS = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10_000, 20_000, 50_000, 100_000, 200_000, 500_000]

/** The longest round distance whose bar is at most `maxPx` wide, in metres, with its width in px. */
export function scaleBar(metresPerPx: number, maxPx = 130): { metres: number; px: number; label: string } | null {
  if (!Number.isFinite(metresPerPx) || metresPerPx <= 0) return null
  const metres = [...STEPS].reverse().find((m) => m / metresPerPx <= maxPx) ?? STEPS[0]
  return { metres, px: metres / metresPerPx, label: metres >= 1000 ? `${metres / 1000} km` : `${metres} m` }
}

const mercX = (lon: number) => (lon + 180) / 360
const mercY = (lat: number) => {
  const s = Math.sin((lat * Math.PI) / 180)
  return 0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)
}

/** Where a scene lies in a w × h frame when it is fitted with `pad` px around it, as the map fits it (Web Mercator),
 *  so the picture can be in place before the map exists. */
export function fitRect(b: Bounds, w: number, h: number, pad: number): { x: number; y: number; w: number; h: number } {
  const [s, west, n, e] = b
  const dx = mercX(e) - mercX(west)
  const dy = mercY(s) - mercY(n)
  const k = Math.min(Math.max(1, w - 2 * pad) / dx, Math.max(1, h - 2 * pad) / dy)
  const iw = dx * k
  const ih = dy * k
  return { x: (w - iw) / 2, y: (h - ih) / 2, w: iw, h: ih }
}

/** Metres on the ground per px, for a scene drawn `px` wide. */
export function metresPerPx(b: Bounds, px: number): number {
  const lat = ((b[0] + b[2]) / 2) * (Math.PI / 180)
  return ((b[3] - b[1]) * 111_320 * Math.cos(lat)) / px
}

/** The scale of a picture that fills its frame's width: the longest round distance up to 28% of the width, as a share
 *  of it, so the bar stays true at any size without measuring anything. */
export function niceShare(b: Bounds): { share: number; label: string } | null {
  const s = scaleBar(metresPerPx(b, 1000), 280)
  return s && { share: s.px / 1000, label: s.label }
}
