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

  it('shows one whole picture without a divider', () => {
    render(<SwipeMap bounds={BOUNDS} scene="site" left={{ url: 'a.png', label: 'Radar' }} label="Map" strip="Site" />)
    expect(screen.queryByRole('slider')).toBeNull()
    expect(screen.getByAltText('Radar')).toBeTruthy()
  })
})
