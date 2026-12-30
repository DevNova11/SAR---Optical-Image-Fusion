import { act, cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { DotCIChart, PAPER, useWidth, wordShift } from './charts'

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

const wide = (width: number) => vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockReturnValue({ width } as DOMRect)

function Probe() {
  const [ref, w] = useWidth<HTMLDivElement>()
  return <div ref={ref}>{w}</div>
}

describe('the width of a chart', () => {
  it('is that of its place, and on paper no more than a sheet holds', () => {
    wide(1313)
    render(<Probe />)
    expect(screen.getByText('1313')).toBeTruthy()
    act(() => void window.dispatchEvent(new Event('beforeprint')))
    expect(screen.getByText(String(PAPER))).toBeTruthy()
    act(() => void window.dispatchEvent(new Event('afterprint')))
    expect(screen.getByText('1313')).toBeTruthy()
  })

  it('stays as it is on paper where it is narrower', () => {
    wide(480)
    render(<Probe />)
    act(() => void window.dispatchEvent(new Event('beforeprint')))
    expect(screen.getByText('480')).toBeTruthy()
  })

  it('reaches the drawing', () => {
    wide(1313)
    render(<DotCIChart rows={[{ id: 'a', label: 'A', value: 1, ci: [0.5, 1.5], color: '#000000' }]} zeroLabel="zero" unit="dB" ariaLabel="Gains" />)
    const chart = screen.getByRole('img', { name: 'Gains' })
    expect(chart.getAttribute('width')).toBe('1313')
    act(() => void window.dispatchEvent(new Event('beforeprint')))
    expect(chart.getAttribute('width')).toBe(String(PAPER))
  })
})

describe('the word beside a dot', () => {
  const word = { x: 276, y: 415, wide: 24, side: 'left' as const }
  it('stays where it is while no line runs through it', () => {
    expect(wordShift(word, [])).toBe(0)
    expect(wordShift(word, [[[289, 415], [340, 477]]])).toBe(0) // a line on the other side of the dot
  })
  it('steps down from a line above it, up from one below it', () => {
    expect(wordShift(word, [[[250, 399], [289, 415], [340, 477]]])).toBe(13)
    expect(wordShift(word, [[[250, 431], [289, 415]]])).toBe(-13)
    expect(wordShift({ ...word, x: 302, side: 'right' }, [[[289, 415], [340, 415]]])).toBe(13)
  })
  it('stays put where both ways are crossed too', () => {
    expect(wordShift(word, [[[264, 300], [264, 500]]])).toBe(0)
  })
})
