import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import type { Bounds } from '../lib/api'
import { SwipeMap } from './SwipeMap'

// jsdom has no WebGL: the pictures have to stand on their own, as they do in a browser without it
beforeEach(() => {
  vi.stubGlobal('ResizeObserver', undefined)
  vi.spyOn(console, 'error').mockImplementation(() => {})
})
afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

const BOUNDS: Bounds = [12.4, 75.72, 12.44, 75.76]
const map = (right: string, date: string) => (
  <SwipeMap
    bounds={BOUNDS}
    scene="site"
    left={{ url: 'a.png', label: '1 Feb 2018' }}
    right={{ url: right, label: date }}
    label="Map of the site"
    strip="Site"
  />
)

describe('a scene with a divider', () => {
  it('names both sides, and the divider cuts the right picture', () => {
    render(map('b.png', '1 Feb 2020'))
    const right = screen.getByAltText('Right: 1 Feb 2020')
    expect(screen.getByAltText('Left: 1 Feb 2018')).toBeTruthy()
    const layer = right.closest<HTMLElement>('.scene-layer')!
    expect(layer.style.clipPath).toBe('inset(0 0 0 50%)')
    fireEvent.keyDown(screen.getByRole('slider'), { key: 'ArrowRight' })
    expect(layer.style.clipPath).toBe('inset(0 0 0 55%)')
  })

  it('starts a fresh image for a new picture and leaves the other side alone', () => {
    const { rerender } = render(map('b.png', '1 Feb 2020'))
    const [left, right] = [screen.getByAltText('Left: 1 Feb 2018'), screen.getByAltText('Right: 1 Feb 2020')]
    act(() => {
      fireEvent.load(left)
      fireEvent.load(right)
    })
    rerender(map('c.png', '1 Feb 2022'))
    expect(screen.getByAltText('Right: 1 Feb 2022')).not.toBe(right)
    expect(screen.getByAltText('Left: 1 Feb 2018')).toBe(left)
  })

  it('says on the tag when a picture could not load', () => {
    const { container } = render(map('b.png', '1 Feb 2020'))
    fireEvent.error(screen.getByAltText('Right: 1 Feb 2020'))
    expect(container.querySelector('.tag.right')?.textContent).toBe('1 Feb 2020: could not load')
    expect(container.querySelector('.tag.left')?.textContent).toBe('1 Feb 2018')
  })

  it('knows the shape and the scale it has on paper, where the scene fills the frame', () => {
    const { container } = render(map('b.png', '1 Feb 2020'))
    const ratio = Number(container.querySelector<HTMLElement>('.print-frame')!.style.getPropertyValue('--ratio'))
    expect(ratio).toBeGreaterThan(0.9)
    expect(ratio).toBeLessThan(1.02) // 0.04 degrees each way, a little north of the equator
    const paper = container.querySelector('.on-paper')!
    expect(paper.textContent).toBe('1 km')
    expect(parseFloat(paper.querySelector('i')!.style.width)).toBeCloseTo(1000 / 43.486, 1) // of the 4,348.6 m that the picture is wide
  })

  it('shows the two pictures in turn on request, each under its own name, and goes back to the divider', () => {
    vi.useFakeTimers()
    const { container, rerender } = render(map('b.png', '1 Feb 2020'))
    const layer = screen.getByAltText('Right: 1 Feb 2020').closest<HTMLElement>('.scene-layer')!
    const off = () => [...container.querySelectorAll('.tag')].map((t) => t.classList.contains('off'))
    const blink = screen.getByRole('button', { name: 'Blink' })
    fireEvent.click(blink)
    expect(blink.getAttribute('aria-pressed')).toBe('true')
    expect(screen.queryByRole('slider')).toBeNull()
    expect([layer.style.clipPath, off()]).toEqual(['inset(0 0 0 100%)', [false, true]]) // the left one, whole
    act(() => void vi.advanceTimersByTime(750))
    expect([layer.style.clipPath, off()]).toEqual(['inset(0 0 0 0%)', [true, false]])
    fireEvent.click(blink)
    expect([layer.style.clipPath, off()]).toEqual(['inset(0 0 0 50%)', [false, false]])
    fireEvent.click(blink)
    rerender(<SwipeMap bounds={BOUNDS} scene="site" left={{ url: 'a.png', label: 'Radar' }} label="Map" strip="Site" />) // nothing left to take turns with
    rerender(map('b.png', '1 Feb 2020'))
    expect(screen.getByRole('button', { name: 'Blink' }).getAttribute('aria-pressed')).toBe('false')
    vi.useRealTimers()
  })

  it('lets another picture be put on the left, by the name on its tag', () => {
    const onChange = vi.fn()
    const groups = [{ label: 'Images', items: [{ id: 'cloud', label: 'Cloudy input' }, { id: 'true', label: 'True image' }] }]
    const { container } = render(
      <SwipeMap bounds={BOUNDS} scene="site" left={{ url: 'a.png', label: 'Cloudy input' }} right={{ url: 'b.png', label: 'Fusion fill' }} leftChoice={{ value: 'cloud', groups, onChange }} label="Map" strip="Site" />,
    )
    expect(container.querySelector('.tag.left > span')?.textContent).toBe('Cloudy input')
    const select = screen.getByRole<HTMLSelectElement>('combobox', { name: 'Picture on the left' })
    expect(select.value).toBe('cloud')
    fireEvent.change(select, { target: { value: 'true' } })
    expect(onChange).toHaveBeenCalledWith('true')
  })

  it('shows one whole picture without a divider', () => {
    render(<SwipeMap bounds={BOUNDS} scene="site" left={{ url: 'a.png', label: 'Radar' }} label="Map" strip="Site" />)
    expect(screen.queryByRole('slider')).toBeNull()
    expect(screen.queryByRole('button', { name: 'Blink' })).toBeNull()
    expect(screen.getByAltText('Radar')).toBeTruthy()
  })
})
