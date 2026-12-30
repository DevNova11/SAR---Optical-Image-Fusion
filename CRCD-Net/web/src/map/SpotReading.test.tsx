import { act, cleanup, render } from '@testing-library/react'
import type { Map as MapLibreMap } from 'maplibre-gl'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import type { Bounds } from '../lib/api'
import type { Spot } from '../lib/spot'
import { SpotReading } from './SpotReading'

// a picture of two halves, Forest on the left and Urban on the right, without a real canvas
beforeEach(() => {
  vi.useFakeTimers()
  vi.stubGlobal('Image', class { src = ''; naturalWidth = 2; naturalHeight = 1; decode = () => Promise.resolve() })
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue({ drawImage() {}, getImageData: () => ({ width: 2, height: 1, data: new Uint8ClampedArray([44, 160, 44, 255, 214, 39, 40, 255]) }) } as never)
})
afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

const BOUNDS: Bounds = [12, 75, 13, 76]
const spot: Spot = {
  plates: [{ url: 'lc.png', key: [{ label: 'Forest', color: '#2ca02c' }, { label: 'Urban', color: '#d62728' }] }],
  rows: ([e]) => (e ? [{ name: 'Class', value: e.label, color: e.color }] : []),
}
function fakeMap() {
  const on = new Map<string, (e: unknown) => void>()
  const map = { on: (k: string, f: (e: unknown) => void) => on.set(k, f), off: (k: string) => on.delete(k), isMoving: () => false } as unknown as MapLibreMap
  const fire = (kind: string, lng = 0, lat = 0) => act(async () => on.get(kind)?.({ lngLat: { lng, lat }, point: { x: 10, y: 10 } }))
  return { map, on, fire }
}

it('appears where the pointer rests, follows it, and goes when the map moves', async () => {
  const { map, on, fire } = fakeMap()
  const { container, unmount } = render(<SpotReading map={map} bounds={BOUNDS} spot={spot} />)
  const said = () => container.querySelector('.spot')?.textContent?.replace(/\u00a0/g, ' ')
  await fire('mousemove', 75.25, 12.5)
  expect(said()).toBeUndefined() // only crossing
  await act(async () => void (await vi.advanceTimersByTimeAsync(300)))
  expect(said()).toBe('ClassForest12.5000° N, 75.2500° E')
  await fire('mousemove', 75.75, 12.25)
  expect(said()).toBe('ClassUrban12.2500° N, 75.7500° E')
  await fire('movestart')
  expect(said()).toBeUndefined()
  unmount()
  expect(on.size).toBe(0)
})

it('answers a tap at once and says nothing outside the scene', async () => {
  const { map, fire } = fakeMap()
  const { container } = render(<SpotReading map={map} bounds={BOUNDS} spot={spot} />)
  await fire('click', 75.75, 12.5)
  expect(container.querySelector('.spot')?.textContent).toContain('Urban')
  expect(container.querySelector('.spot-mark')).toBeTruthy()
  await fire('click', 77, 12.5)
  expect(container.querySelector('.spot')).toBeNull()
})
