/** What a picture on a map is doing: not in yet, in, or failed to load. */
export type OverlayState = 'loading' | 'ready' | 'failed'

/** The label on a map side: it names the picture, and says so while that picture is not the one on show. */
export const overlayLabel = (label: string, state: OverlayState) =>
  state === 'loading' ? `${label}: loading` : state === 'failed' ? `${label}: could not load` : label
