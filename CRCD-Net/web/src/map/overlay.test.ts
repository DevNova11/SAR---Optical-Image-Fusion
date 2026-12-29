import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { overlayLabel, watchOverlay, type ImageEvents, type OverlayState } from './overlay'

type Listener = (e: object) => void

function fakeSource() {
  const on: Record<string, Set<Listener>> = { data: new Set(), error: new Set() }
  const src: ImageEvents = { on: (t, f) => on[t].add(f), off: (t, f) => on[t].delete(f) }
  return { src, fire: (t: 'data' | 'error', e = {}) => [...on[t]].forEach((f) => f(e)), listeners: () => on.data.size + on.error.size }
}

describe('watchOverlay', () => {
  beforeEach(() => vi.useFakeTimers())
  afterEach(() => vi.useRealTimers())

  it('swaps a quick picture with no blank frame', () => {
    const s = fakeSource()
    const states: OverlayState[] = []
    const start = vi.fn()
    watchOverlay(s.src, start, (x) => states.push(x))
    expect(start).toHaveBeenCalledOnce()
    s.fire('data', { sourceDataType: 'content' }) // the corners moved; the picture is still the old one
    expect(states).toEqual([])
    s.fire('data', { sourceDataType: 'metadata' })
    vi.runAllTimers()
    expect(states).toEqual(['ready'])
    expect(s.listeners()).toBe(0)
  })

  it('reports a slow picture as loading, so the old one is not shown under the new label', () => {
    const s = fakeSource()
    const states: OverlayState[] = []
    watchOverlay(s.src, () => {}, (x) => states.push(x))
    vi.advanceTimersByTime(200)
    expect(states).toEqual(['loading'])
    s.fire('data', { sourceDataType: 'metadata' })
    expect(states).toEqual(['loading', 'ready'])
  })

  it('reports a failure, and says nothing after the clean-up', () => {
    const s = fakeSource()
    const states: OverlayState[] = []
    watchOverlay(s.src, () => {}, (x) => states.push(x))
    s.fire('error')
    vi.runAllTimers()
    expect(states).toEqual(['failed'])
    const stop = watchOverlay(s.src, () => {}, (x) => states.push(x))
    stop()
    s.fire('data', { sourceDataType: 'metadata' })
    vi.runAllTimers()
    expect(states).toEqual(['failed'])
    expect(s.listeners()).toBe(0)
  })
})

it('the label names the picture and says when it is not the one on show', () => {
  expect(overlayLabel('Radar', 'ready')).toBe('Radar')
  expect(overlayLabel('Radar', 'loading')).toBe('Radar: loading')
  expect(overlayLabel('Radar', 'failed')).toBe('Radar: could not load')
})
