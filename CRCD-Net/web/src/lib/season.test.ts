import { describe, expect, it } from 'vitest'
import { seasonAdvice, seasonGap, seasonNote, usualDay } from './season'

describe('the season of the dates', () => {
  it('is compared without the year, and around the turn of it', () => {
    expect(seasonGap(['2018-02-01', '2020-02-01', '2024-02-01'])).toBe(0)
    expect(seasonGap(['2020-12-20', '2023-01-15'])).toBe(26)
    expect(seasonGap(['2018-06-02', '2020-10-02'])).toBe(122)
    expect(seasonGap(['2020-01-01', '2021-07-02'])).toBe(182) // no two days lie further apart
    expect(seasonGap(['2024-02-29', '2025-03-01'])).toBe(0) // the leap day counts as the day after 28 February
    expect(seasonGap(['2024-02-01'])).toBe(0)
  })

  it('is mentioned where it can pass for change, and nowhere else', () => {
    expect(seasonNote(['2018-02-01', '2024-02-01'])).toBeNull()
    expect(seasonNote(['2020-02-01', '2023-03-15'])).toBeNull() // within the days one clear image is made from
    expect(seasonNote(['2018-06-02', '2020-10-02'])).toMatch(/^The two dates lie in different seasons/)
    expect(seasonNote(['2018-02-01', '2020-02-01', '2021-08-20'])).toMatch(/^These dates lie in different seasons/)
  })

  it('is part of the advice on dates that are still to be chosen', () => {
    expect(seasonAdvice(['2020-02-01', '2026-02-01'])).toBe('One season, as in most images the models learned from.')
    expect(seasonAdvice(['2021-08-20', '2023-08-20'])).toMatch(/^One season\. .*early February/)
    expect(seasonAdvice(['2021-12-20', '2023-04-21', '2024-08-20'])).toMatch(/different seasons.*same day in other years/)
  })

  it('starts from the summer far in the north, and warns of its winter', () => {
    expect(usualDay()).toBe('02-01')
    expect(usualDay(17.4)).toBe('02-01')
    expect(usualDay(-41)).toBe('02-01') // summer there
    expect(usualDay(52.5)).toBe('07-01')
    expect(seasonAdvice(['2020-02-01', '2026-02-01'], 52.5)).toMatch(/winter this far north: snow/)
    expect(seasonAdvice(['2020-07-01', '2026-07-01'], 52.5)).toBe('One season.')
    expect(seasonAdvice(['2020-02-01', '2026-07-01'], 52.5)).toMatch(/different seasons/)
  })
})
