import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { useRef, useState } from 'react'
import { afterEach, describe, expect, it } from 'vitest'
import { nextSwipePos, posFromPointer, SwipeHandle } from './Swipe'
import { Takeaway, WithIds } from './ui'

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

  it('is a slider for the keyboard', () => {
    function Divider() {
      const [pos, setPos] = useState(50)
      return <SwipeHandle pos={pos} setPos={setPos} box={useRef(null)} label="Divider" />
    }
    render(<Divider />)
    const knob = screen.getByRole('slider', { name: 'Divider' })
    expect(knob.getAttribute('aria-valuenow')).toBe('50')
    fireEvent.keyDown(knob, { key: 'ArrowLeft' })
    expect(knob.getAttribute('aria-valuenow')).toBe('45')
    expect(knob.getAttribute('aria-valuetext')).toBe('45% of the width shows the left picture')
    fireEvent.keyDown(knob, { key: 'End' })
    expect(knob.getAttribute('aria-valuenow')).toBe('100')
    fireEvent.keyDown(knob, { key: 'Tab' })
    expect(knob.getAttribute('aria-valuenow')).toBe('100')
  })
})

describe('the takeaway', () => {
  it('is announced politely', () => {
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
  it('sets run IDs apart and leaves the words around them alone', () => {
    const { container } = render(<WithIds text="No fill − Fusion e01_crcdnet_v2" />)
    const ids = container.querySelectorAll('.id')
    expect([...ids].map((n) => n.textContent)).toEqual(['e01_crcdnet_v2'])
    expect(container.textContent).toBe('No fill − Fusion e01_crcdnet_v2')
  })
  it('lets an ID break after an underscore, and leaves it as it was', () => {
    const { container } = render(<WithIds text="c04_p2_temporal" />)
    expect(container.querySelector('.id')!.innerHTML).toBe('c04_<wbr>p2_<wbr>temporal')
    expect(container.textContent).toBe('c04_p2_temporal')
  })
})
