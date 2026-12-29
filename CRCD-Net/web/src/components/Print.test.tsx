import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { Print, Thumbs } from './Print'

afterEach(cleanup)

const ITEMS = [
  { id: 'a', label: 'Cloudy input', src: 'a.png' },
  { id: 'b', label: 'Labels', src: null },
  { id: 'c', label: 'Radar', src: 'c.png' },
]

describe('small prints', () => {
  it('are a radio group: a click or an arrow key picks one, and one without a picture is skipped', () => {
    const onChange = vi.fn()
    render(<Thumbs items={ITEMS} value="a" onChange={onChange} label="Picture on show" />)
    const group = screen.getByRole('radiogroup', { name: 'Picture on show' })
    expect(screen.getByRole('radio', { name: 'Cloudy input' }).getAttribute('aria-checked')).toBe('true')
    expect((screen.getByRole('radio', { name: 'Labels' }) as HTMLButtonElement).disabled).toBe(true)
    fireEvent.keyDown(group, { key: 'ArrowRight' })
    expect(onChange).toHaveBeenLastCalledWith('c')
    fireEvent.click(screen.getByRole('radio', { name: 'Radar' }))
    expect(onChange).toHaveBeenCalledTimes(2)
  })

  it('can be reached by keyboard when none of them is on show', () => {
    const onChange = vi.fn()
    render(<Thumbs items={ITEMS} value="" onChange={onChange} label="Maps" />)
    const tabs = screen.getAllByRole('radio').map((b) => b.tabIndex)
    expect(tabs).toEqual([0, -1, -1])
    expect(screen.getAllByRole('radio').every((b) => b.getAttribute('aria-checked') === 'false')).toBe(true)
    fireEvent.keyDown(screen.getByRole('radiogroup', { name: 'Maps' }), { key: 'ArrowRight' })
    expect(onChange).toHaveBeenLastCalledWith('a')
    fireEvent.keyDown(screen.getByRole('radiogroup', { name: 'Maps' }), { key: 'ArrowLeft' })
    expect(onChange).toHaveBeenLastCalledWith('c')
  })

  it('hold two pictures side by side, or one lying on another', () => {
    const { container } = render(
      <Thumbs
        items={[
          { id: 'two', label: 'True colour', src: 'left.png', pair: 'right.png' },
          { id: 'over', label: 'Priority', src: 'map.png', under: 'ground.png', pixels: true },
        ]}
        value="two"
        onChange={() => {}}
        label="Pictures"
      />,
    )
    expect(container.querySelector('.pair .thumb-half img')?.getAttribute('src')).toBe('right.png')
    expect(container.querySelector('.thumb-under img')?.getAttribute('src')).toBe('ground.png')
  })
})

it('a print carries its caption and its credit', () => {
  render(
    <Print strip="Madikeri, 1 Feb 2024" credit="Basemap: Esri">
      <img src="x.png" alt="Madikeri" />
    </Print>,
  )
  const figure = screen.getByRole('figure')
  expect(figure.querySelector('figcaption')?.textContent).toBe('Madikeri, 1 Feb 2024')
  expect(figure.textContent).toContain('Basemap: Esri')
})
