/** What the picture on a map is doing: not in yet, in, or failed to load. */
export type OverlayState = 'loading' | 'ready' | 'failed'

/** The part of MapLibre's ImageSource used here (so the logic can be tested without WebGL). */
export interface ImageEvents {
  on(type: 'data' | 'error', f: (e: object) => void): unknown
  off(type: 'data' | 'error', f: (e: object) => void): unknown
}

/** Run `start` (which points the source at a new picture) and report when that picture is in. MapLibre keeps drawing
 *  the old picture until then, or for good if the new one fails, while the label beside it already names the new
 *  one; the caller hides the overlay on 'loading' and 'failed'. A picture that arrives within `holdMs` swaps without
 *  a blank frame in between. Returns the clean-up. */
export function watchOverlay(src: ImageEvents, start: () => void, onState: (s: OverlayState) => void, holdMs = 150): () => void {
  const timer = setTimeout(() => onState('loading'), holdMs)
  const stop = () => {
    clearTimeout(timer)
    src.off('data', onData)
    src.off('error', onError)
  }
  // MapLibre fires 'metadata' once the image is decoded and set; 'content' only says that the corners moved
  const onData = (e: object) => {
    if (!('sourceDataType' in e) || e.sourceDataType !== 'metadata') return
    stop()
    onState('ready')
  }
  const onError = () => {
    stop()
    onState('failed')
  }
  src.on('data', onData)
  src.on('error', onError)
  start()
  return stop
}

/** The label on a map side: it names the picture, and says so while that picture is not the one on show. */
export const overlayLabel = (label: string, state: OverlayState) =>
  state === 'loading' ? `${label}: loading` : state === 'failed' ? `${label}: could not load` : label
