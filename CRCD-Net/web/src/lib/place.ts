// The place on a page. The way back leads to where one was, as does a reload; a page one goes to opens at its top.
// The browser's own memory for this is switched off: a page is made in the background while the one before it stays on
// screen, and the browser would move that one.

const STORE = 'crcd-places'
const MOVES = ['wheel', 'touchstart', 'pointerdown', 'keydown'] as const
const places = new Map<string, number>()
let open = { id: '', page: '' } // the entry of the browser's history that is open
let shown = '' // the page on screen; for a moment still the one before
let stop = () => {}

/** Every entry of the history carries a name of its own, which outlives a reload. */
function name(): string {
  const s = window.history.state as { place?: string } | null
  if (s?.place) return s.place
  const place = `${Date.now().toString(36)}-${places.size}-${Math.random().toString(36).slice(2, 7)}`
  window.history.replaceState({ ...s, place }, '')
  return place
}

const keep = () => {
  if (shown === open.page) places.set(open.id, window.scrollY)
}

/** Once, before the first page is drawn. */
export function startPlaces(page: string) {
  window.history.scrollRestoration = 'manual'
  try {
    for (const [id, y] of JSON.parse(window.sessionStorage.getItem(STORE) ?? '[]') as [string, number][]) places.set(id, y)
  } catch {
    // no storage, or something else in it: a reload then opens at the top
  }
  open = { id: name(), page }
  window.addEventListener('pagehide', () => {
    keep()
    try {
      window.sessionStorage.setItem(STORE, JSON.stringify([...places].slice(-60)))
    } catch {
      // as above
    }
  })
}

/** The address has changed to one of `page`. What is on screen has not yet. */
export function turnTo(page: string) {
  keep()
  open = { id: name(), page }
}

/** `page` is on screen now: go to the place it was left at, or to its top. */
export function arriveAt(page: string) {
  shown = page
  stop()
  const y = places.get(open.id) ?? 0
  const go = () => window.scrollTo({ top: y, behavior: 'instant' })
  go()
  if (!y) return
  // what fills the page may still be on its way: stay at the place while it grows, unless the reader moves
  const grown = new ResizeObserver(go)
  const end = window.setTimeout(() => stop(), 3000)
  const done = () => {
    grown.disconnect()
    window.clearTimeout(end)
    MOVES.forEach((m) => window.removeEventListener(m, done))
    stop = () => {}
  }
  stop = done
  grown.observe(document.body)
  MOVES.forEach((m) => window.addEventListener(m, done, { passive: true }))
}
