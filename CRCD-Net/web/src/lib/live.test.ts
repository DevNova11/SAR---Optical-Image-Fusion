import { describe, expect, it } from 'vitest'
import type { LiveLimits } from './api'
import { liveBox, prettyAoi } from './format'
import {
  boxAround,
  boxFrom,
  boxOfName,
  boxProblem,
  datesProblem,
  defaultDates,
  defaultRealWindow,
  liveNameOf,
  parsePoint,
  realWindowProblem,
  sideKm,
  spreadDates,
} from './live'

const LIM: LiveLimits = {
  min_side_km: 1,
  max_side_km: 10,
  max_area_km2: 25,
  earliest: '2017-04-01',
  latest: '2026-11-28',
  min_gap_days: 30,
  n_dates: { min: 2, max: 6, default: 4 },
  disclaimer: '',
  real: { min_days: 30, max_days: 1098, pairs: { min: 1, max: 4, default: 2 } },
}

describe('live areas', () => {
  it('checks the real-cloud search window like the server', () => {
    expect(defaultRealWindow(LIM)).toEqual({ start: '2025-11-28', end: '2026-11-28' })
    expect(realWindowProblem('2025-11-28', '2026-11-28', LIM)).toBeNull()
    expect(realWindowProblem('2026-11-01', '2026-11-28', LIM)).toBe('Search at least 30 days.')
    expect(realWindowProblem('2022-01-01', '2026-11-28', LIM)).toBe('Search at most 3 years at a time.')
    expect(realWindowProblem('2016-01-01', '2017-06-01', LIM)).toMatch(/^Dates must be between/)
    expect(realWindowProblem('', '2026-11-28', LIM)).toBe('Pick a start and an end date.')
    expect(defaultRealWindow({ ...LIM, latest: '2017-09-01' }).start).toBe('2017-04-01') // clamped to the earliest
  })
  it('names a box the way the server does, and reads it back', () => {
    expect(liveNameOf([77.5946, 12.9716, 77.61, 13.0012])).toBe('live_12p9716_77p5946_13p0012_77p6100')
    expect(liveNameOf([-0.1, -1.5, 0.1, -1.4])).toBe('live_m1p5000_m0p1000_m1p4000_0p1000')
    expect(liveBox('live_m1p5000_m0p1000_m1p4000_0p1000')).toEqual({ s: -1.5, w: -0.1, n: -1.4, e: 0.1 })
    expect(prettyAoi('live_17p4150_78p4650_17p4350_78p4950')).toBe('Area 17.425°\u00a0N 78.480°\u00a0E')
    expect(liveBox('custom_18p6600_81p2000')).toBeNull()
  })

  it('reads a box back from its name, exactly', () => {
    const b: [number, number, number, number] = [78.4624, 17.4136, 78.4934, 17.4356]
    expect(boxOfName(liveNameOf(b))).toEqual(b)
    expect(boxOfName(liveNameOf([-0.1, -1.5, 0.1, -1.4]))).toEqual([-0.1, -1.5, 0.1, -1.4])
    expect(boxOfName('telangana_rural')).toBeNull()
  })

  it('reads a typed centre point, and refuses one it cannot use', () => {
    expect(parsePoint('17.425', ' 78.478 ')).toEqual([17.425, 78.478])
    expect(parsePoint('−33.9', '-70.6')).toEqual([-33.9, -70.6])
    expect(parsePoint('', '78.4')).toBeNull()
    expect(parsePoint('17.4', 'east')).toBeNull()
    expect(parsePoint('-60', '10')).toBeNull() // south of Sentinel‑2's reach
    expect(parsePoint('85', '10')).toBeNull()
    expect(parsePoint('10', '181')).toBeNull()
  })

  it('makes boxes from corners or a centre point', () => {
    expect(boxFrom([78.49, 17.435], [78.465, 17.415])).toEqual([78.465, 17.415, 78.49, 17.435])
    const b = boxAround(17.425, 78.4775, 2)
    const [w, h] = sideKm(b)
    expect(w).toBeCloseTo(2, 1)
    expect(h).toBeCloseTo(2, 1)
  })

  it('says what is wrong with a box before it is sent', () => {
    expect(boxProblem(null, LIM)).toMatch(/Draw a box/)
    expect(boxProblem([10, 45, 10.005, 45.02], LIM)).toMatch(/at least 1 km/)
    expect(boxProblem([10, 45, 10.2, 45.2], LIM)).toMatch(/under 10 km/)
    expect(boxProblem([10, 45, 10.03, 45.02], LIM)).toBeNull()
  })

  it('keeps to one day of the year where the two dates lie whole years apart, exactly like the server', () => {
    expect(spreadDates('2020-02-01', '2026-02-01', 4)).toEqual(['2020-02-01', '2022-02-01', '2024-02-01', '2026-02-01'])
    expect(spreadDates('2021-12-20', '2025-12-20', 4)).toEqual(['2021-12-20', '2022-12-20', '2024-12-20', '2025-12-20'])
    // not quite the same day: the dates between follow the first, the last one stays as it was picked
    expect(spreadDates('2020-02-01', '2024-02-20', 3)).toEqual(['2020-02-01', '2022-02-01', '2024-02-20'])
    expect(spreadDates('2020-12-25', '2023-01-05', 3)).toEqual(['2020-12-25', '2021-12-25', '2023-01-05'])
    expect(spreadDates('2020-02-29', '2023-02-28', 4)).toEqual(['2020-02-29', '2021-02-28', '2022-02-28', '2023-02-28'])
    // too few years for so many dates, or another season: evenly spaced
    expect(spreadDates('2020-02-01', '2022-02-01', 4)).toEqual(['2020-02-01', '2020-10-02', '2021-06-02', '2022-02-01'])
    expect(spreadDates('2020-02-01', '2024-08-01', 3)).toEqual(['2020-02-01', '2022-05-03', '2024-08-01'])
  })

  it('spreads dates exactly like the server (halves to even)', () => {
    expect(spreadDates('2020-01-01', '2020-12-31', 4)).toEqual(['2020-01-01', '2020-05-02', '2020-08-31', '2020-12-31'])
    expect(spreadDates('2020-01-01', '2021-01-01', 4)).toEqual(['2020-01-01', '2020-05-02', '2020-09-01', '2021-01-01'])
    // 5 days over 2 gaps: 2.5 -> 2 (Python's round), not 3
    expect(spreadDates('2020-01-01', '2020-01-06', 3)).toEqual(['2020-01-01', '2020-01-03', '2020-01-06'])
    expect(spreadDates('bad', '2020-01-06', 3)).toEqual([])
  })

  it('checks dates and picks sensible defaults', () => {
    expect(datesProblem('2016-01-01', '2020-01-01', 4, LIM)).toMatch(/between/)
    expect(datesProblem('2020-01-01', '2020-02-01', 4, LIM)).toMatch(/90 days/)
    expect(datesProblem('2020-01-01', '2021-01-01', 4, LIM)).toBeNull()
    expect(defaultDates(LIM)).toEqual({ start: '2020-02-01', end: '2026-02-01' })
    // the server allows them, and they fall on one day of the year
    const d = defaultDates(LIM)
    expect(datesProblem(d.start, d.end, LIM.n_dates.default, LIM)).toBeNull()
    expect(new Set(spreadDates(d.start, d.end, LIM.n_dates.default).map((x) => x.slice(5)))).toEqual(new Set(['02-01']))
    // before 1 February has come, the last one is a year older; and never before the first allowed date
    expect(defaultDates({ ...LIM, latest: '2027-01-20' })).toEqual({ start: '2020-02-01', end: '2026-02-01' })
    expect(defaultDates({ ...LIM, latest: '2022-06-01' })).toEqual({ start: '2018-02-01', end: '2022-02-01' })
    // far in the north they are summer days
    expect(defaultDates(LIM, 52.5)).toEqual({ start: '2020-07-01', end: '2026-07-01' })
    expect(defaultDates({ ...LIM, latest: '2022-07-02' }, 52.5)).toEqual({ start: '2017-07-01', end: '2022-07-01' })
  })
})
