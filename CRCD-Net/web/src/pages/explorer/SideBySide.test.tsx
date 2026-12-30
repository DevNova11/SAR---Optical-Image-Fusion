import { cleanup, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { CompareResult, MethodResult } from '../../lib/api'
import { sureClaim } from '../../lib/takeaway'
import { SideBySide } from './SideBySide'

const doubt = [
  { label: 'under 10%', color: '#f3f3ef' },
  { label: 'over 50%', color: '#1e1f1c' },
]
vi.mock('../../lib/data', () => ({ useData: () => ({ meta: { data: { classes: [{ name: 'Forest', color: '#2ca02c' }], checkpoints: {}, doubt } } }) }))
vi.mock('../../lib/keyout', () => ({ useKeyedOut: (u: string) => u }))

afterEach(cleanup)

const scores = { psnr_hidden: 27.6, rmse_hidden: 0.02, miou_hidden: 0.6, agree_hidden: 0.9, miou_whole: 0.6, iou_hidden: null, fractions_hidden: null }
const sure = { from: 0.9, share: 0.52, agrees: 0.968, rest_agrees: 0.741 }
const method = (id: string, more: Partial<MethodResult> = {}) =>
  ({ method: id, status: 'ok', message: '', scores, images: { filled: `/${id}.png`, landcover: `/${id}_lc.png`, agreement: `/${id}_ag.png` }, ...more }) as unknown as MethodResult
const withDoubt = (id: string) => method(id, { sure, images: { landcover: `/${id}_lc.png`, agreement: `/${id}_ag.png`, doubt: `/${id}_doubt.png` } })
const run = (methods: MethodResult[], more: object = {}) =>
  ({ key: 'k', mode: 'drawn', settings: { aoi: 'site', date: '2024-02-01' }, scene: { hidden_fraction: 0.25 }, reference: { true_optical: '/t.png', input_cloudy: '/c.png', labels: '/l.png' }, methods, disclaimer: '', ...more }) as unknown as CompareResult

const show = (r: CompareResult, onShow = vi.fn()) => {
  render(<SideBySide result={r} colors={{}} shown="cmp:lc:multidate" onShow={onShow} />)
  return onShow
}

describe('what a map says about its own doubt', () => {
  it('is one sentence with the shares of this run', () => {
    expect(sureClaim(method('multidate', { sure }))).toBe('Multi‑date fill: at least 90% sure of 52% of the gap, and 97% of that agrees. Of the rest, 74% does.')
    expect(sureClaim(method('multidate', { sure: { ...sure, rest_agrees: null } }))).toBe('Multi‑date fill: at least 90% sure of 52% of the gap, and 97% of that agrees.')
    expect(sureClaim(method('multidate', { sure: { ...sure, agrees: null, rest_agrees: null } }))).toBe('Multi‑date fill: at least 90% sure of 52% of the gap.') // nothing to check it against
    expect(sureClaim(method('multidate', { sure: { ...sure, agrees: 0.998 } }))).toMatch(/and over 99% of that agrees/)
    expect(sureClaim(method('multidate'))).toBeNull()
  })
})

describe('the contact sheet', () => {
  it('has a row for doubt, its key and its sentence where the estimate holds', () => {
    const onShow = show(run([withDoubt('multidate'), method('cloud_aware')]))
    const row = screen.getByRole('row', { name: /^Doubt/ })
    expect(within(row).getAllByRole('button')).toHaveLength(1)
    expect(within(row).getByText('no estimate')).toBeTruthy()
    expect(screen.getByText(/^No estimate is drawn where/)).toBeTruthy()
    within(row).getByRole('button').click()
    expect(onShow).toHaveBeenCalledWith('cmp:doubt:multidate')
    expect(within(screen.getByRole('list', { name: 'Chance that the class is wrong' })).getAllByRole('listitem').map((x) => x.textContent)).toEqual(['under 10%', 'over 50%'])
    expect(screen.getByText(/^Multi‑date fill: at least 90% sure of 52%/)).toBeTruthy()
    cleanup()
    show(run([withDoubt('multidate'), withDoubt('updated')])) // nothing to explain when every map has one
    expect(screen.queryByText(/no estimate/i)).toBeNull()
  })

  it('shows the images the multi-date fill was made from, oldest first, and opens one large', () => {
    const onShow = show(run([method('multidate', { refs: ['2022-02-01', '2018-02-01'] }), method('fusion')]))
    const list = screen.getByRole('list', { name: 'What the multi‑date fill is made from' })
    expect(within(list).getAllByRole('listitem').map((x) => x.textContent?.replace(/\s/g, ' '))).toEqual(['1 Feb 2018 6 years earlier', '1 Feb 2022 2 years earlier'])
    within(list).getAllByRole('button')[0].click()
    expect(onShow).toHaveBeenCalledWith('date:2018-02-01')
    cleanup()
    show(run([method('fusion')])) // no such fill in this run
    expect(screen.queryByText('What the multi‑date fill is made from')).toBeNull()
  })

  it('announces a way that failed; one that could not run says why in the table above', () => {
    show(run([method('fusion', { status: 'error', message: 'the weights file is damaged' }), method('updated', { status: 'unavailable', message: 'this place has no Dynamic World map of another date' })]))
    expect(screen.getAllByRole('status').map((x) => x.textContent)).toEqual(['Fusion fill failed: the weights file is damaged'])
    expect(screen.queryByText(/no Dynamic World map/)).toBeNull()
  })

  it('says nothing about doubt for a classifier without the numbers', () => {
    show(run([method('multidate'), method('fusion')]))
    expect(screen.queryByText('Doubt')).toBeNull()
    expect(screen.queryByText('Chance that the class is wrong')).toBeNull()
    expect(screen.getByRole('row', { name: /^Agreement/ })).toBeTruthy()
  })
})
