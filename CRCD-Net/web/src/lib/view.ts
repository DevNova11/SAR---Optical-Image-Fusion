// Moving the page for the visitor, only when it helps.

export const still = () => !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

/** How much of an element shows in the window, 0 to 1 (of the window's height when the element is taller). */
export function shareInView(r: { top: number; bottom: number }, windowHeight: number): number {
  const tall = Math.min(r.bottom - r.top, windowHeight)
  return tall <= 0 ? 0 : Math.max(0, Math.min(r.bottom, windowHeight) - Math.max(r.top, 0)) / tall
}

/** Scroll to an element, at the visitor's own preference for motion. */
export function goTo(el: Element | null | undefined, block: ScrollLogicalPosition = 'start') {
  el?.scrollIntoView?.({ block, behavior: still() ? 'auto' : 'smooth' })
}

/** A finger, not a mouse: hints say "pinch" where they would say "scroll". */
export const touch = () => !!window.matchMedia?.('(pointer: coarse)').matches

/** On a phone the picture is far above the button that changes it: go to it, unless at least half of it shows. */
export function reveal(el: Element | null | undefined) {
  if (el && shareInView(el.getBoundingClientRect(), window.innerHeight) < 0.5) goTo(el)
}
