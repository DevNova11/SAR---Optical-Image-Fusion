import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { useRef } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { openingPos } from './Uncover'

const left = { label: 'Cloudy day', src: 'a.webp', alt: 'cloud' }
const right = { label: 'Clear day', src: 'b.webp', alt: 'no cloud' }

describe('two pictures under one divider', () => {
  let frames: FrameRequestCallback[] = []
  const run = (ms: number) => act(() => frames.splice(0).forEach((f) => f(ms)))
  const pos = () => Number(screen.getByRole('slider').getAttribute('aria-valuenow'))
  /** a new visit: the module remembers that the opening was shown */
  async function open(reduce = false) {
    vi.resetModules()
    vi.stubGlobal('matchMedia', () => ({ matches: reduce }))
    const { Uncover } = await import('./Uncover')
    const Frame = () => {
      const box = useRef<HTMLDivElement>(null)
      return (
        <div ref={box}>
          <Uncover left={left} right={right} box={box} />
        </div>
      )
    }
    const view = render(<Frame />)
    return { ...view, Frame, loaded: () => view.container.querySelectorAll('img').forEach((i) => fireEvent.load(i)) }
  }

  beforeEach(() => {
    frames = []
    vi.stubGlobal('requestAnimationFrame', (f: FrameRequestCallback) => frames.push(f))
    vi.stubGlobal('cancelAnimationFrame', () => (frames = []))
  })
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it('shows the whole cloud first, then moves across, and never back', () => {
    const way = Array.from({ length: 40 }, (_, i) => openingPos(i * 50))
    expect(way[0]).toBe(100)
    expect(openingPos(450)).toBe(100)
    expect(way.every((p, i) => !i || p <= way[i - 1])).toBe(true)
    expect(openingPos(1700)).toBe(42)
    expect(openingPos(9999)).toBe(42)
  })

  it('waits for both pictures, opens once, and stays open on the way back to the page', async () => {
    const { Frame, loaded, unmount, container } = await open()
    expect(pos()).toBe(100)
    expect(container.querySelector('.tag.right')!.className).toContain('off') // its picture is still covered
    expect(frames).toHaveLength(0)
    loaded()
    run(1000)
    run(1000 + 1000)
    expect(pos()).toBeLessThan(100)
    run(1000 + 1800)
    expect(pos()).toBe(42)
    expect(container.querySelector('.tag.right')!.className).not.toContain('off')
    unmount()
    render(<Frame />)
    expect(pos()).toBe(42)
  })

  it('gives way to a touch, and does not move for who asked for less motion', async () => {
    const a = await open()
    a.loaded()
    run(1000)
    run(2000)
    fireEvent.keyDown(screen.getByRole('slider'), { key: 'End' })
    run(3500)
    expect(pos()).toBe(100)
    cleanup()
    const b = await open(true)
    expect(pos()).toBe(42)
    b.loaded()
    expect(frames).toHaveLength(0)
  })
})
