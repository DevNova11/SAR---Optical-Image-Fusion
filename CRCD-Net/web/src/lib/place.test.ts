import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

let y = 0
let room = 10_000 // how far the page can scroll
let grow = () => {}
const grown: (() => void)[] = []

beforeEach(() => {
  vi.resetModules()
  window.sessionStorage.clear()
  y = 0
  room = 10_000
  grown.length = 0
  grow = () => grown.forEach((f) => f())
  vi.spyOn(window, 'scrollY', 'get').mockImplementation(() => y)
  window.scrollTo = ((o: { top: number }) => {
    y = Math.min(o.top, room)
  }) as typeof window.scrollTo
  vi.stubGlobal(
    'ResizeObserver',
    class {
      f: () => void
      constructor(f: () => void) {
        this.f = f
      }
      observe() {
        grown.push(this.f)
      }
      disconnect() {
        grown.splice(grown.indexOf(this.f), 1)
      }
    },
  )
})
afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

const changed = () => new Promise((r) => window.addEventListener('hashchange', r, { once: true }))
/** The app, opened at an address. */
async function opened(hash: string, page: string) {
  if (window.location.hash !== hash) {
    const done = changed()
    window.location.hash = hash
    await done
  }
  const p = await import('./place')
  p.startPlaces(page)
  p.arriveAt(page)
  return p
}
/** To another address, by a link or through the history, and what the app does then. */
async function to(p: typeof import('./place'), how: () => void, page: string, shown = true) {
  const done = changed()
  how()
  await done
  p.turnTo(page)
  if (shown) p.arriveAt(page)
}

describe('the place on a page', () => {
  it('is the top on a new page, and on the way back where one left it', async () => {
    const p = await opened('#/results', 'results')
    y = 5350
    await to(p, () => (window.location.hash = '#/provenance'), 'provenance')
    expect(y).toBe(0)
    y = 700
    await to(p, () => window.history.back(), 'results')
    expect(y).toBe(5350)
    await to(p, () => window.history.forward(), 'provenance')
    expect(y).toBe(700)
    await to(p, () => (window.location.hash = '#/results'), 'results') // the same address, but a new visit
    expect(y).toBe(0)
  })

  it('is kept while a page fills, until the reader moves', async () => {
    const p = await opened('#/change', 'change')
    y = 1300
    await to(p, () => (window.location.hash = '#/'), 'overview')
    room = 200 // only its frame is there at first
    await to(p, () => window.history.back(), 'change')
    expect(y).toBe(200)
    room = 5000
    grow()
    expect(y).toBe(1300)
    window.dispatchEvent(new Event('wheel'))
    y = 900
    grow()
    expect(y).toBe(900)
  })

  it('of a page that was never drawn is not taken from the one before it', async () => {
    const p = await opened('#/change', 'change')
    y = 1300
    await to(p, () => (window.location.hash = '#/results'), 'results', false) // still being made
    await to(p, () => (window.location.hash = '#/'), 'overview')
    y = 40
    await to(p, () => window.history.back(), 'results')
    expect(y).toBe(0)
  })

  it('outlives a reload', async () => {
    await opened('#/results', 'results')
    y = 2000
    window.dispatchEvent(new Event('pagehide'))
    vi.resetModules()
    y = 0
    await opened('#/results', 'results')
    expect(y).toBe(2000)
  })
})
