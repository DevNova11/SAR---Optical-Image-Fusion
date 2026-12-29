import { describe, expect, it } from 'vitest'
import type { Bounds } from './api'
import { fitRect, metresPerPx, niceShare, scaleBar } from './scale'

const SITE: Bounds = [12.4, 75.72, 12.44, 75.76] // south, west, north, east: about 4.4 km a side

describe('the scale in a print’s margin', () => {
  it('is the longest round distance that fits, drawn to scale', () => {
    expect(scaleBar(10, 130)).toEqual({ metres: 1000, px: 100, label: '1 km' })
    expect(scaleBar(3, 130)).toEqual({ metres: 200, px: 200 / 3, label: '200 m' })
    expect(scaleBar(0)).toBeNull()
    expect(scaleBar(NaN)).toBeNull()
  })

  it('knows the ground under a pixel at the site’s latitude', () => {
    const wide = (75.76 - 75.72) * 111_320 * Math.cos((12.42 * Math.PI) / 180)
    expect(metresPerPx(SITE, 400)).toBeCloseTo(wide / 400, 6)
  })

  it('gives a share of the width, so it stays true at any size', () => {
    const s = niceShare(SITE)!
    expect(s.label).toBe('1 km')
    expect(s.share).toBeCloseTo(1000 / (metresPerPx(SITE, 1) * 1), 6)
    expect(s.share).toBeLessThanOrEqual(0.28)
  })
})

describe('a scene fitted in a frame', () => {
  it('is centred, keeps its shape and leaves the margin asked for', () => {
    const r = fitRect(SITE, 800, 400, 20)
    expect(r.h).toBeCloseTo(360)
    expect(r.x + r.w / 2).toBeCloseTo(400)
    expect(r.y).toBeCloseTo(20)
    const tall = fitRect(SITE, 300, 900, 20)
    expect(tall.w).toBeCloseTo(260)
    expect(tall.w / tall.h).toBeCloseTo(r.w / r.h, 6)
  })
})
