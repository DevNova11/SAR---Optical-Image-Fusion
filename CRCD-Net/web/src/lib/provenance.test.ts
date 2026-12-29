import { describe, expect, it } from 'vitest'
import type { Hotspot, ProvenanceResult, SavedProvRun } from './api'
import { boxPicture, cropAround, describeHotspot, filterHotspots, fmtHa, heldShare, hotspotAt, hotspotsCsv, isSavedRun, legendShares, openerRun, pickDates, toggleDate } from './provenance'
import { buildHash, parseHash } from './router'

const DATES = ['2018-02-01', '2019-02-01', '2020-02-01', '2021-02-01', '2022-02-01', '2023-02-01', '2024-02-01', '2025-02-01', '2026-02-01']

function hotspot(over: Partial<Hotspot> = {}): Hotspot {
  return {
    rank: 1,
    hotspot_id: 'HS-001',
    centroid_rc: [275, 109],
    bounding_box: [272, 107, 281, 112],
    area_pixels: 16,
    area_hectares: 0.16,
    area_km2: 0.0016,
    previous_class: 'Agriculture',
    current_class: 'Urban',
    transition: 'Agriculture -> Urban (Urban Expansion)',
    transition_category: 'Agriculture -> Urban',
    first_detected: '2020-02-01',
    last_confirmed: '2024-02-01',
    observations: 4,
    persistence_score: 1,
    persistence_level: 'Confirmed',
    change_magnitude: 0.588,
    sar_evidence: 0.836,
    optical_evidence: 0.34,
    sensor_agreement: 0.483,
    sensor_attribution: 'SAR-supported',
    confidence: 0.814,
    confidence_level: 'HIGH',
    priority_score: 0.778,
    priority_level: 'HIGH',
    trajectory: ['Agriculture', 'Urban', 'Urban', 'Urban'],
    first_detected_interpolated: false,
    ...over,
  }
}

describe('provenance route', () => {
  it('is a page of its own and keeps its dates in the URL', () => {
    const h = buildHash('provenance', { aoi: 'mandya_city', dates: '2018-02-01,2024-02-01' })
    expect(h).toBe('#/provenance?aoi=mandya_city&dates=2018-02-01%2C2024-02-01')
    expect(parseHash(h)).toEqual({ page: 'provenance', params: { aoi: 'mandya_city', dates: '2018-02-01,2024-02-01' } })
  })
})

describe('date selection', () => {
  it('defaults to the last 8 dates and keeps only valid, unique, sorted dates from the URL', () => {
    expect(pickDates(undefined, DATES)).toEqual(DATES.slice(-8))
    expect(pickDates('2024-02-01, 2018-02-01,2018-02-01,1999-01-01', DATES)).toEqual(['2018-02-01', '2024-02-01'])
    expect(pickDates('2024-02-01', DATES)).toEqual(DATES.slice(-8)) // one valid date is not enough: default
    expect(pickDates('', DATES.slice(0, 3))).toEqual(DATES.slice(0, 3))
  })

  it('refuses a toggle that would leave fewer than 2 or more than 8 dates', () => {
    expect(toggleDate(['2018-02-01', '2024-02-01'], '2020-02-01')).toEqual(['2018-02-01', '2020-02-01', '2024-02-01'])
    expect(toggleDate(['2018-02-01', '2020-02-01', '2024-02-01'], '2020-02-01')).toEqual(['2018-02-01', '2024-02-01'])
    expect(toggleDate(['2018-02-01', '2024-02-01'], '2024-02-01')).toEqual(['2018-02-01', '2024-02-01'])
    const eight = DATES.slice(0, 8)
    expect(toggleDate(eight, DATES[8])).toBe(eight)
  })
})

describe('hotspot crop', () => {
  it('centres a padded square on the box and maps it to CSS background maths', () => {
    const c = cropAround([272, 107, 281, 112], [447, 439])
    const [top, left, side] = c.window
    expect(side).toBe(48) // a 10 x 6 box padded by 12 is smaller than the 48 px floor
    expect(top).toBe(Math.round((272 + 282) / 2 - 24))
    expect(left).toBe(Math.round((107 + 113) / 2 - 24))
    // the image is scaled so that `side` pixels fill the element
    expect(c.bgSize).toBe(`${+((439 / 48) * 100).toFixed(4)}% ${+((447 / 48) * 100).toFixed(4)}%`)
    // background-position % = offset / (image - window)
    expect(c.bgPosition).toBe(`${+((left / (439 - 48)) * 100).toFixed(4)}% ${+((top / (447 - 48)) * 100).toFixed(4)}%`)
    expect(c.box).toEqual({
      left: `${+(((107 - left) / 48) * 100).toFixed(4)}%`,
      top: `${+(((272 - top) / 48) * 100).toFixed(4)}%`,
      width: `${+((6 / 48) * 100).toFixed(4)}%`,
      height: `${+((10 / 48) * 100).toFixed(4)}%`,
    })
  })

  it('stays inside the image at the edges and never asks for a window larger than the image', () => {
    const corner = cropAround([0, 0, 3, 3], [100, 100])
    expect(corner.window.slice(0, 2)).toEqual([0, 0])
    expect(corner.bgPosition).toBe('0% 0%')
    const far = cropAround([96, 96, 99, 99], [100, 100])
    expect(far.window).toEqual([52, 52, 48])
    expect(far.bgPosition).toBe('100% 100%')
    const tiny = cropAround([1, 1, 5, 5], [30, 40])
    expect(tiny.window[2]).toBe(30)
  })
})

describe('hotspot text and export', () => {
  it('describes a hotspot without the engine’s “verified” or a percentage confidence', () => {
    const t = describeHotspot(hotspot())
    expect(t).toContain('Agriculture to urban over 0.16 ha, first seen on 1 Feb 2020 and still there on 1 Feb 2024')
    expect(t).toContain('the radar signal moved more than the optical one')
    expect(t).toContain('The rules call its persistence “confirmed”')
    expect(t).not.toMatch(/verified|%/i)
    expect(describeHotspot(hotspot({ sensor_attribution: 'Low-evidence / Ambiguous', last_confirmed: '2020-02-01' }))).toContain(
      '. The rules',
    )
  })

  it('formats hectares with sensible precision', () => {
    expect(fmtHa(0.163)).toBe('0.16 ha')
    expect(fmtHa(4.27)).toBe('4.3 ha')
    expect(fmtHa(477.26)).toBe('477 ha')
  })

  it('filters by priority in rank order', () => {
    const hs = [hotspot({ rank: 3, priority_level: 'LOW', hotspot_id: 'c' }), hotspot({ rank: 1, hotspot_id: 'a' }), hotspot({ rank: 2, priority_level: 'MEDIUM', hotspot_id: 'b' })]
    expect(filterHotspots(hs, new Set()).map((h) => h.hotspot_id)).toEqual(['a', 'b', 'c'])
    expect(filterHotspots(hs, new Set(['LOW', 'HIGH'])).map((h) => h.hotspot_id)).toEqual(['a', 'c'])
  })

  it('writes a CSV that says what it is and quotes awkward cells', () => {
    const csv = hotspotsCsv([hotspot({ transition_category: 'A, "B"' })], { aoi: 'mandya_city', dates: ['2018-02-01', '2024-02-01'] })
    const lines = csv.trimEnd().split('\n')
    expect(lines[0]).toMatch(/^# .*mandya_city.*Rule-based screening, not an evaluated result\.$/)
    expect(lines[1].split(',')[0]).toBe('rank')
    expect(lines).toHaveLength(3)
    expect(lines[2]).toContain('"A, ""B"""')
    expect(lines[2]).toContain(',Agriculture Urban Urban Urban')
  })

  it('joins legend entries to their share, in legend order, with null for a missing share', () => {
    const legend = [
      { id: 'LOW', label: 'Low', color: '#000' },
      { id: 'HIGH', label: 'High', color: '#fff' },
    ]
    expect(legendShares(legend, [{ id: 'HIGH', fraction: 0.2 }]).map((x) => x.fraction)).toEqual([null, 0.2])
  })
})

describe('a hotspot on the map', () => {
  it('is found by a click: the smallest box around the pixel wins, and a miss finds none', () => {
    const big = hotspot({ hotspot_id: 'big', bounding_box: [0, 0, 100, 100] })
    const small = hotspot({ hotspot_id: 'small', bounding_box: [40, 40, 50, 50] })
    expect(hotspotAt([big, small], 45, 45)?.hotspot_id).toBe('small')
    expect(hotspotAt([big, small], 10, 90)?.hotspot_id).toBe('big')
    expect(hotspotAt([big, small], 200, 5)).toBeUndefined()
  })

  it('is boxed by a picture of the whole site, so that the box lies where the hotspot is', () => {
    const svg = decodeURIComponent(boxPicture([272, 107, 281, 112], [447, 439], 3).replace('data:image/svg+xml,', ''))
    expect(svg).toContain('viewBox="0 0 439 447"') // width first
    expect(svg).toContain('x="104" y="269" width="12" height="16"') // 6 x 10 pixels and 3 of air on each side
    expect(svg.match(/<rect /g)).toHaveLength(2)
  })
})

describe('what held to the last date', () => {
  it('is a share of the pixels that changed at any date, not of the site', () => {
    const r = (moved: number) =>
      ({ moved_fraction: moved, map_shares: { persistence: [{ id: 'Persistent', fraction: 0.05 }, { id: 'Confirmed', fraction: 0.04 }, { id: 'Transient', fraction: 0.11 }] } }) as unknown as ProvenanceResult
    expect(heldShare(r(0.2))).toBeCloseTo(0.45)
    expect(heldShare(r(0))).toBeNull()
  })
})

describe('saved runs', () => {
  const run = (aoi: string, split: SavedProvRun['split'], dates = DATES.slice(0, 2)): SavedProvRun => ({ aoi, split, dates, created: null })

  it('opens on the newest validation run, then any study site, never on a live area', () => {
    expect(openerRun([run('live_x', 'live'), run('t', 'train'), run('v1', 'val'), run('v2', 'val')])?.aoi).toBe('v1')
    expect(openerRun([run('live_x', 'live'), run('t', 'train')])?.aoi).toBe('t')
    expect(openerRun([run('live_x', 'live')])).toBeUndefined()
    expect(openerRun([])).toBeUndefined()
  })

  it('counts a selection as saved only for the same site and the same dates', () => {
    const saved = [run('v1', 'val')]
    expect(isSavedRun(saved, 'v1', DATES.slice(0, 2))).toBe(true)
    expect(isSavedRun(saved, 'v1', DATES.slice(0, 3))).toBe(false)
    expect(isSavedRun(saved, 'v2', DATES.slice(0, 2))).toBe(false)
  })
})
