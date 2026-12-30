import { afterEach, describe, expect, it, vi } from 'vitest'
import { fmtSides } from './format'
import { goTo, printPage, reveal, shareInView } from './view'

const at = (top: number, bottom: number) => {
  const el = document.createElement('div')
  el.getBoundingClientRect = () => ({ top, bottom }) as DOMRect
  el.scrollIntoView = vi.fn()
  return el
}
const motion = (reduced: boolean) => vi.stubGlobal('matchMedia', () => ({ matches: reduced }))
afterEach(() => vi.unstubAllGlobals())

describe('moving the page for the visitor', () => {
  it('measures how much of a picture shows', () => {
    expect(shareInView({ top: 100, bottom: 500 }, 800)).toBe(1)
    expect(shareInView({ top: -300, bottom: 100 }, 800)).toBe(0.25)
    expect(shareInView({ top: -900, bottom: -100 }, 800)).toBe(0)
    expect(shareInView({ top: 0, bottom: 1600 }, 800)).toBe(1) // taller than the window, and filling it
    expect(shareInView({ top: 5, bottom: 5 }, 800)).toBe(0)
  })

  it('goes to a picture that is off the screen, and leaves one that shows alone', () => {
    motion(false)
    const above = at(-900, -500)
    reveal(above)
    expect(above.scrollIntoView).toHaveBeenCalledWith({ block: 'start', behavior: 'smooth' })
    const shown = at(60, 460)
    reveal(shown)
    expect(shown.scrollIntoView).not.toHaveBeenCalled()
    expect(() => reveal(null)).not.toThrow()
  })

  it('fetches the pictures further down before it prints, and does not wait for one that never comes', async () => {
    vi.useFakeTimers()
    const print = vi.fn()
    vi.stubGlobal('print', print)
    const [far, broken, stuck] = [new Image(), new Image(), new Image()]
    let arrive = () => {}
    far.decode = () => new Promise<void>((r) => (arrive = r))
    broken.decode = () => Promise.reject(new Error('no such file'))
    for (const i of [far, broken]) {
      i.loading = 'lazy'
      document.body.append(i)
    }
    const done = printPage()
    expect([far.loading, broken.loading]).toEqual(['eager', 'eager'])
    await vi.advanceTimersByTimeAsync(50)
    expect(print).not.toHaveBeenCalled()
    arrive()
    await done
    expect(print).toHaveBeenCalledTimes(1)

    stuck.decode = () => new Promise<void>(() => {})
    document.body.append(stuck)
    const late = printPage(3000)
    await vi.advanceTimersByTimeAsync(3000)
    await late
    expect(print).toHaveBeenCalledTimes(2)
    document.body.replaceChildren()
    vi.useRealTimers()
  })

  it('jumps instead of gliding for a visitor who asked for less motion', () => {
    motion(true)
    const el = at(-900, -500)
    goTo(el)
    expect(el.scrollIntoView).toHaveBeenCalledWith({ block: 'start', behavior: 'auto' })
  })
})

describe('sizes', () => {
  it('keeps "4.4 × 4.5 km" on one line', () => {
    expect(fmtSides(4.41, 4.52)).toBe('4.4\u00a0×\u00a04.5\u00a0km')
    expect(fmtSides(2, 0.962)).toBe('2.0\u00a0×\u00a00.96\u00a0km')
    expect(fmtSides(2011.95, 1480.41)).toBe('2,012\u00a0×\u00a01,480\u00a0km')
  })
})
