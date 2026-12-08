import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'
import { nextSwipePos, posFromPointer, Swipe } from './Swipe'
import { FigTitle, Takeaway, WithIds } from './ui'

afterEach(cleanup)

describe('swipe divider', () => {
  it('moves by 5 with the arrows, 1 with shift, and jumps with Home and End, clamped to 0..100', () => {
    expect(nextSwipePos(50, 'ArrowLeft')).toBe(45)
    expect(nextSwipePos(50, 'ArrowRight', true)).toBe(51)
    expect(nextSwipePos(2, 'ArrowLeft')).toBe(0)
    expect(nextSwipePos(98, 'ArrowUp')).toBe(100)
    expect(nextSwipePos(50, 'Home')).toBe(0)
    expect(nextSwipePos(50, 'End')).toBe(100)
    expect(nextSwipePos(50, 'Enter')).toBeNull()
  })

  it('turns a pointer x into a clamped percentage', () => {
    expect(posFromPointer(150, 100, 200)).toBe(25)
    expect(posFromPointer(0, 100, 200)).toBe(0)
    expect(posFromPointer(999, 100, 200)).toBe(100)
    expect(posFromPointer(10, 0, 0)).toBe(50)
  })

  it('is a keyboard-operable slider that clips the left image', () => {
    render(<Swipe before="a.png" after="b.png" beforeLabel="1 Feb 2016" afterLabel="1 Feb 2023" />)
    const knob = screen.getByRole('slider', { name: 'Before / after divider' })
    expect(knob.getAttribute('aria-valuenow')).toBe('50')
    fireEvent.keyDown(knob, { key: 'ArrowLeft' })
    expect(knob.getAttribute('aria-valuenow')).toBe('45')
    expect((screen.getByAltText('Left: 1 Feb 2016') as HTMLImageElement).style.clipPath).toBe('inset(0 55% 0 0)')
    fireEvent.keyDown(knob, { key: 'End' })
    expect(knob.getAttribute('aria-valuenow')).toBe('100')
  })
})

describe('poster pieces', () => {
  it('numbers figures so a presenter can point at them', () => {
    render(<FigTitle n={2}>Each method, side by side</FigTitle>)
    expect(screen.getByRole('heading', { level: 2 }).textContent).toBe('Fig. 2Each method, side by side')
  })

  it('announces the takeaway politely', () => {
    render(<Takeaway claim="No fill agrees best." />)
    const region = screen.getByRole('region', { name: 'Takeaway' })
    expect(region.getAttribute('aria-live')).toBe('polite')
    expect(region.textContent).toContain('No fill agrees best.')
  })
})

describe('image tile', () => {
  it('shows an image that finished loading before the component looked at it', async () => {
    const { ImageTile } = await import('./ImageTile')
    const complete = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'complete')
    const natural = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'naturalWidth')
    Object.defineProperty(HTMLImageElement.prototype, 'complete', { configurable: true, get: () => true })
    Object.defineProperty(HTMLImageElement.prototype, 'naturalWidth', { configurable: true, get: () => 64 })
    try {
      render(<ImageTile src="cached.png" alt="cached tile" />)
      expect(screen.getByAltText('cached tile').className).toContain('loaded')
    } finally {
      if (complete) Object.defineProperty(HTMLImageElement.prototype, 'complete', complete)
      if (natural) Object.defineProperty(HTMLImageElement.prototype, 'naturalWidth', natural)
    }
  })
})

describe('WithIds', () => {
  it('sets run IDs in mono and leaves the words around them alone', () => {
    const { container } = render(<WithIds text="No fill − Fusion e01_crcdnet_v2" />)
    const ids = container.querySelectorAll('.mono')
    expect([...ids].map((n) => n.textContent)).toEqual(['e01_crcdnet_v2'])
    expect(container.textContent).toBe('No fill − Fusion e01_crcdnet_v2')
  })
})
