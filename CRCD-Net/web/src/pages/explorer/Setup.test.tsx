import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { CompareResult, MethodResult } from '../../lib/api'
import { seriesColors } from '../../lib/colors'
import { listDates, METHOD_ORDER, methodNote, Methods } from './Setup'

afterEach(cleanup)

const scores = { psnr_hidden: 27.6, rmse_hidden: null, miou_hidden: 0.6, agree_hidden: null, miou_whole: null, iou_hidden: null, fractions_hidden: null }
const result = (methods: Partial<MethodResult>[]) => ({ methods: methods.map((m) => ({ status: 'ok', scores, images: {}, ...m })) }) as unknown as CompareResult

describe('the dates behind the multi-date fill', () => {
  it('are written once where only the year differs, oldest first', () => {
    expect(listDates(['2020-02-01', '2022-02-01', '2018-02-01'])).toMatch(/^1\sFeb\s2018, 2020 and 2022$/)
    expect(listDates(['2020-10-02', '2016-02-01'])).toMatch(/^1\sFeb\s2016 and 2\sOct\s2020$/)
    expect(listDates(['2020-10-02'])).toMatch(/^2\sOct\s2020$/)
  })

  it('a way that could not be taken says why in their place', () => {
    const why = 'this place has no Dynamic World map of another date'
    expect(methodNote('updated', result([{ method: 'updated', status: 'unavailable', message: why, refs: null }]))).toBe(`Not run: ${why}.`)
  })

  it('are named under the method after a run, and only then', () => {
    expect(methodNote('multidate', null)).toMatch(/^Other clear dates/)
    expect(methodNote('multidate', result([{ method: 'multidate', refs: ['2020-02-01', '2018-02-01'] }]))).toMatch(/^From 1\sFeb\s2018 and 2020,/)
    expect(methodNote('multidate', result([{ method: 'multidate', status: 'unavailable', refs: null }]))).toMatch(/^Other clear dates/)
    expect(methodNote('fusion', result([{ method: 'fusion' }]))).toMatch(/^Our network/)
    expect(methodNote('updated', result([{ method: 'updated', refs: ['2020-02-01', '2018-02-01'] }]))).toMatch(/^Dynamic World’s maps of 1\sFeb\s2018 and 2020,/)
  })
})

describe('the images of the same days', () => {
  const run = (near: string[], refs: string[], near_shown: number) =>
    ({ mode: 'real', settings: { t_ref: null }, real: { near_shown }, methods: [{ method: 'multidate', status: 'ok', scores, images: {}, refs, near }] }) as unknown as CompareResult
  const said = (r: CompareResult) => methodNote('multidate', r).replace(/\s/g, ' ')

  it('are named before the older dates, with what they show of the gap', () => {
    expect(said(run(['2024-06-16'], ['2022-02-01', '2020-02-01'], 0.98))).toBe('From 16 Jun 2024, which shows 98% of the gap, and from 1 Feb 2020 and 2022. All fitted to this image.')
    expect(said(run(['2024-06-21', '2024-06-16'], ['2022-02-01'], 0.8))).toBe('From 16 Jun 2024 and 21 Jun 2024, which show 80% of the gap, and from 1 Feb 2022. All fitted to this image.')
    expect(said(run(['2024-06-16'], [], 0.98))).toBe('From 16 Jun 2024, which shows 98% of the gap. All fitted to this image.')
  })
})

describe('the table of methods', () => {
  it('lists all five, each with its own colour', () => {
    const colors = seriesColors(METHOD_ORDER, 'light')
    expect(new Set(Object.values(colors)).size).toBe(5)
    expect(colors.fusion).toBe(seriesColors(['fusion'], 'light').fusion) // the study's network keeps its blue
    render(<Methods chosen={METHOD_ORDER} onToggle={vi.fn()} colors={colors} result={null} />)
    expect(screen.getAllByRole('button').map((b) => b.textContent)).toEqual(['Multi‑date fill', 'Fusion fill', 'Gaussian fill', 'No fill', 'Updated map'])
  })

  it('says that the updated map has no image to score', () => {
    const none = { ...scores, psnr_hidden: null, miou_hidden: 0.8 }
    render(<Methods chosen={METHOD_ORDER} onToggle={vi.fn()} colors={{}} result={result([{ method: 'updated', scores: none }, { method: 'cloud_aware', scores: { ...none, miou_hidden: 0.5 } }])} />)
    expect(screen.getByText('no image')).toBeTruthy()
    expect(screen.getByText('no fill')).toBeTruthy()
    expect(screen.getByText('0.800').tagName).toBe('B')
  })
})
