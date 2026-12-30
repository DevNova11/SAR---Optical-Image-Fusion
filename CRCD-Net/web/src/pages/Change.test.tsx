import { cleanup, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'
import type { ChangeResult } from '../lib/api'
import { Answer } from './Change'

afterEach(cleanup)

const r = {
  key: 'k',
  settings: { aoi: 'ludhiana_city', split: 'train', d1: '2018-02-01', d2: '2024-02-01', source: 'dw', classifier_ckpt: null },
  area_km2: 20,
  changed_fraction: 0.166,
  by_type: { urban_gain: 0, forest_loss: 0, water_change: 0, other: 0.166 },
  top_changes: [{ from: 'Agriculture', to: 'Bare Land', fraction: 0.16 }],
  change_legend: [
    { type: 'urban_gain', label: 'Urban gain', color: '#ff375f' },
    { type: 'forest_loss', label: 'Forest loss', color: '#ff9f0a' },
    { type: 'water_change', label: 'Water change', color: '#64d2ff' },
    { type: 'other', label: 'Other change', color: '#a55cff' },
  ],
  geotiffs: [],
} as unknown as ChangeResult

describe('what changed, in a table', () => {
  it('gives every colour of the map its share, also what is none of the tracked kinds', () => {
    render(<Answer r={r} busy={false} others={[]} open={() => {}} weigh={() => {}} />)
    const cells = (name: string) =>
      within(screen.getByRole('row', { name: new RegExp(name) }))
        .getAllByRole('cell')
        .map((c) => c.textContent)
    expect(cells('Urban gain')).toEqual(['0%', '0 km²'])
    expect(cells('Other change')).toEqual(['16.6%', '3.32 km²'])
    expect(cells('Any change of class')).toEqual(['16.6%', '3.32 km²'])
  })

  it('explains why the kinds add up to more than the total, only where they do', () => {
    const { rerender } = render(<Answer r={r} busy={false} others={[]} open={() => {}} weigh={() => {}} />)
    expect(screen.queryByText(/add up to more/)).toBeNull()
    rerender(<Answer r={{ ...r, by_type: { urban_gain: 0.02, forest_loss: 0.006, water_change: 0, other: 0.145 } }} busy={false} others={[]} open={() => {}} weigh={() => {}} />)
    expect(screen.getByText(/add up to more/)).toBeTruthy()
  })

  it('points to the agreement with Dynamic World only where it can be worked out', () => {
    const own = { ...r, settings: { ...r.settings, source: 'classifier' } } as ChangeResult
    const { rerender } = render(<Answer r={own} busy={false} others={[]} open={() => {}} weigh={() => {}} />)
    expect(screen.getByText(/not ground truth/).textContent).not.toContain('is below')
    rerender(<Answer r={{ ...own, agreement: {} as ChangeResult['agreement'] }} busy={false} others={[]} open={() => {}} weigh={() => {}} />)
    expect(screen.getByText(/not ground truth/).textContent).toContain('Their agreement with Dynamic World’s change is below.')
  })

  it('says so when the two dates lie in different seasons', () => {
    const { rerender } = render(<Answer r={r} busy={false} others={[]} open={() => {}} weigh={() => {}} />)
    expect(screen.queryByText(/different seasons/)).toBeNull()
    rerender(<Answer r={{ ...r, settings: { ...r.settings, d2: '2024-08-01' } }} busy={false} others={[]} open={() => {}} weigh={() => {}} />)
    expect(screen.getByText(/different seasons/)).toBeTruthy()
  })
})
