import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { niceTicks } from './charts'
import { Segmented } from './ui'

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
