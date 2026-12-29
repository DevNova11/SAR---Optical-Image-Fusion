import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { DotCIChart, niceTicks, tickDigits } from './charts'
import { Swipe } from './Swipe'
import { JumpNav, Segmented } from './ui'

afterEach(cleanup)

describe('Segmented', () => {
  it('is a radio group that moves with the arrow keys', () => {
    const onChange = vi.fn()
    render(
      <Segmented
        label="Date"
        value="a"
        onChange={onChange}
        options={[
          { value: 'a', label: 'A' },
          { value: 'b', label: 'B' },
          { value: 'c', label: 'C', disabled: true },
        ]}
      />,
    )
    const group = screen.getByRole('radiogroup', { name: 'Date' })
    expect(screen.getByRole('radio', { name: 'A' }).getAttribute('aria-checked')).toBe('true')
    fireEvent.keyDown(group, { key: 'ArrowRight' })
    expect(onChange).toHaveBeenLastCalledWith('b')
    fireEvent.keyDown(group, { key: 'ArrowLeft' })
    expect(onChange).toHaveBeenLastCalledWith('b') // wraps over the disabled option
    fireEvent.click(screen.getByRole('radio', { name: 'B' }))
    expect(onChange).toHaveBeenCalledWith('b')
  })
})

describe('niceTicks', () => {
  it('gives clean, ascending ticks that cover the range', () => {
    const t = niceTicks(-0.2, 0.83, 5)
    expect(t[0]).toBeGreaterThanOrEqual(-0.2)
    expect(t[t.length - 1]).toBeLessThanOrEqual(0.83)
    expect(t).toContain(0)
    expect([...t].sort((a, b) => a - b)).toEqual(t)
  })
})

describe('tickDigits', () => {
  it('writes every tick exactly: a 0.25 step is never rounded to 0.3', () => {
    expect(tickDigits([-0.5, -0.25, 0, 0.25, 0.5])).toBe(2)
    expect(tickDigits([0, 0.5, 1])).toBe(1)
    expect(tickDigits([0, 1, 2])).toBe(0)
    expect(tickDigits([0.4, 0.45, 0.5])).toBe(2)
    expect(tickDigits([0, 0.1 + 0.2])).toBe(1)
  })
})

describe('DotCIChart', () => {
  it('prints each value and interval, and marks an off-scale row without repeating its value', () => {
    const { container } = render(
      <DotCIChart
        ariaLabel="gains"
        domain={[-0.2, 1]}
        valueHead="Gain, dB"
        rows={[
          { id: 'a', label: 'Run A', value: 0.67, ci: [0.41, 0.98], color: '#00f' },
          { id: 'b', label: 'Run B', value: -3.29, ci: null, color: '#888' },
        ]}
      />,
    )
    const texts = [...container.querySelectorAll('text')].map((t) => t.textContent)
    expect(texts).toContain('+0.67')
    expect(texts).toContain('−3.29')
    expect(texts).toContain('off scale')
    expect(texts.filter((t) => t?.includes('3.29'))).toHaveLength(1)
    expect(texts).toContain('Gain, dB')
  })
})

describe('JumpNav', () => {
  it('scrolls to the figure and moves focus there', () => {
    const scroll = vi.fn()
    render(
      <>
        <JumpNav items={[{ id: 'fig-x', label: 'Land cover' }]} />
        <h2 id="fig-x">Land cover after filling</h2>
      </>,
    )
    const target = document.getElementById('fig-x')!
    target.scrollIntoView = scroll
    fireEvent.click(screen.getByRole('button', { name: 'Land cover' }))
    expect(scroll).toHaveBeenCalledOnce()
    expect(document.activeElement).toBe(target)
  })
})

describe('Swipe', () => {
  it('starts a fresh image for a new source, so the old picture is never under the new label', () => {
    const { rerender } = render(<Swipe before="a.png" after="b.png" beforeLabel="1 Feb 2018" afterLabel="1 Feb 2020" />)
    const [oldAfter, oldBefore] = [screen.getByAltText('Right: 1 Feb 2020'), screen.getByAltText('Left: 1 Feb 2018')]
    rerender(<Swipe before="a.png" after="c.png" beforeLabel="1 Feb 2018" afterLabel="1 Feb 2022" />)
    expect(screen.getByAltText('Right: 1 Feb 2022')).not.toBe(oldAfter)
    expect(screen.getByAltText('Left: 1 Feb 2018')).toBe(oldBefore)
  })
})
