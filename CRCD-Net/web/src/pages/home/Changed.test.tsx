// @vitest-environment jsdom
import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import change from '../../assets/home/change.json'
import type { ProvMeasured } from '../../lib/api'
import { ALT, Changed, howOften, SEEN } from './Changed'

afterEach(cleanup)
const score = (right: number | null, found: number) => ({ right, found })
const record = { bars: { balanced: score(0.64, 0.26) }, rules: score(0.15, 0.42) } as unknown as ProvMeasured

describe('the change on Home', () => {
  it('draws every line from the first date that shows its change', () => {
    vi.stubGlobal('fetch', vi.fn(() => Promise.reject(new Error('no server'))))
    const { container } = render(<Changed navigate={vi.fn()} />)
    const frames = [...container.querySelectorAll('.contact li')]
    expect(frames).toHaveLength(change.dates.length)
    const lines = frames.map((f) => f.querySelectorAll('svg g').length)
    expect(lines).toEqual(change.dates.map((_, k) => change.spots.filter((s) => s.step <= k).length))
    expect(lines[0]).toBe(0) // nothing can have changed on the first date
    expect(frames[change.spots[0].step].textContent).toContain('for the first time')
    expect(screen.getAllByRole('img').every((i) => /change_|data:image/.test(i.getAttribute('src') ?? ''))).toBe(true)
    vi.unstubAllGlobals()
  })
  it('gives the measured shares, and nothing without a saved run', () => {
    expect(howOften(record)).toBe(
      'On the validation sites 64% of the marked ground changed on Dynamic World’s maps too, against 15% with hand‑set rules. Most change is still missed: it marks 26% of it.',
    )
    expect(howOften(null)).toBeNull()
    expect(howOften({ ...record, bars: { balanced: score(null, 0.26) } } as unknown as ProvMeasured)).toBeNull()
  })
  it('keeps the sentences written by eye with the crop they were written for', () => {
    // another crop, another first hotspot or another verdict of Dynamic World: look at the pictures again, then change this and them
    expect({ aoi: change.aoi, dates: change.dates.length, top: change.top, left: change.left, step: change.spots[0].step, dw: change.spots[0].dw_changed }).toEqual({
      aoi: 'madikeri_forest_town', dates: 4, top: 286, left: 282, step: 1, dw: 0,
    })
    expect(ALT).toHaveLength(change.dates.length)
    expect(SEEN).toContain('no change there')
    expect(change.spots).toHaveLength(1) // nothing on the ground cleared by 2024: “is missed”
  })
})
