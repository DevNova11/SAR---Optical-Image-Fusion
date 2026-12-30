import { afterEach, describe, expect, it, vi } from 'vitest'
import { api, type Hotspot, type ProvenanceResult, type ProvMeasured } from './api'
import {
  aboutSwaps, boxPicture, countsSwaps, cropAround, describeHotspot, filterHotspots, fmtHa, hotspotAt, hotspotsCsv, legendShares, offersSwaps, pickBar, pickDates, secondOpinion, sharperImages, stillThere,
  toggleDate,
} from './provenance'
import { buildHash, parseHash } from './router'

const DATES = ['2018-02-01', '2019-02-01', '2020-02-01', '2021-02-01', '2022-02-01', '2023-02-01', '2024-02-01', '2025-02-01', '2026-02-01']

function hotspot(over: Partial<Hotspot> = {}): Hotspot {
  return {
    rank: 1,
    bounding_box: [272, 107, 281, 112],
    centre: [276, 109],
    lonlat: [76.9037, 12.5117],
    area_pixels: 673,
    area_hectares: 6.73,
    likelihood: 0.545,
    expected_hectares: 3.67,
    kind: 'urban',
    previous_class: 'Agriculture',
    current_class: 'Urban',
    same_kind: 0.99,
    first_seen: '2022-02-01',
    last_before: '2020-02-01',
    optical: 3.04,
    radar: 13.68,
    dw: { sure: 0.62, changed: 0.92 },
    trajectory: [
      { class: 'Agriculture', probability: 0.76 },
      { class: 'Agriculture', probability: 0.59 },
      { class: 'Urban', probability: 0.94 },
    ],
    ...over,
  }
}

describe('asking the server for a reading', () => {
  afterEach(() => vi.unstubAllGlobals())
  it('says outright whether swaps count: without a word an area outside the study leaves them out, a site of the study does not', () => {
    const get = vi.fn((_: string) => Promise.resolve(new Response('{}', { headers: { 'Content-Type': 'application/json' } })))
    vi.stubGlobal('fetch', get)
    for (const swaps of [true, false, undefined]) void api.provenance({ aoi: 'live_a', dates: DATES.slice(0, 2), swaps })
    expect(get.mock.calls.map(([url]) => new URLSearchParams(url.split('?')[1]).get('swaps'))).toEqual(['1', '0', null])
    expect(get.mock.calls[0][0]).toContain('aoi=live_a')
  })
})

describe('swaps between farmland and forest', () => {
  const r = (share: number, swaps = true, split = 'val', surer = share) => {
    const at = (x: number) => ({ aside_fraction: swaps ? null : x, map_shares: { kind: swaps ? [{ id: 'swap', fraction: x }] : [] } })
    return { settings: { swaps, split }, bars: { more: at(share), balanced: at(share), surer: at(surer) } } as unknown as ProvenanceResult
  }
  const m = { kinds: { rows: [{ id: 'swap', bars: { balanced: { right: { share: 0.25, sites: 12 } } } }] } } as unknown as ProvMeasured
  it('says how much ground that is, shown or left out', () => {
    expect(aboutSwaps(r(0.031), 'balanced', m)).toBe('They are 3.1% of this site.')
    expect(aboutSwaps(r(0.031, false), 'balanced', m)).toBe('3.1% of this site, left out.')
    expect(aboutSwaps(r(0), 'balanced', m)).toBe('There are none here at this setting.')
  })
  it('does not call a trace of it none', () => {
    expect(aboutSwaps(r(0.0003), 'balanced', m)).toBe('They are less than 0.1% of this site.')
    expect(aboutSwaps(r(0.0003, false), 'balanced', m)).toBe('Less than 0.1% of this site, left out.')
  })
  it('adds what such a swap is worth where the network does not know the region', () => {
    const worth = 'In regions new to the network 25% of such ground had changed on Dynamic World’s maps.'
    expect(aboutSwaps(r(0.2, true, 'live'), 'balanced', m)).toBe(`They are 20.0% of this area. ${worth}`)
    expect(aboutSwaps(r(0.2, false, 'live'), 'balanced', m)).toBe(`20.0% of this area, left out. ${worth}`)
    expect(aboutSwaps(r(0.2, true, 'live'), 'balanced', null)).toBe('They are 20.0% of this area.') // not measured: nothing is claimed
    expect(aboutSwaps(r(0, false, 'live'), 'balanced', m)).toBe('There are none here at this setting.')
  })
  it('counts them on the study’s sites, leaves them out anywhere else, and does what a visitor says', () => {
    expect((['train', 'val', 'unassigned', 'live'] as const).map((s) => countsSwaps(s))).toEqual([true, true, true, false])
    expect([countsSwaps('val', '0'), countsSwaps('live', '1'), countsSwaps('live', '0')]).toEqual([false, true, false])
  })
  it('offers the choice only where there is something to choose, and keeps it once made', () => {
    expect([r(0.031), r(0), r(0.031, false), r(0, true, 'val', 0.01), null].map((x) => offersSwaps(x))).toEqual([true, false, true, true, false])
    expect([offersSwaps(r(0, false), '0'), offersSwaps(null, '0')]).toEqual([true, false])
  })
})

describe('provenance route', () => {
  it('is a page of its own and keeps its dates and its setting in the URL', () => {
    const h = buildHash('provenance', { aoi: 'mandya_city', dates: '2018-02-01,2024-02-01', bar: 'surer' })
    expect(h).toBe('#/provenance?aoi=mandya_city&dates=2018-02-01%2C2024-02-01&bar=surer')
    expect(parseHash(h)).toEqual({ page: 'provenance', params: { aoi: 'mandya_city', dates: '2018-02-01,2024-02-01', bar: 'surer' } })
  })
  it('opens on the middle setting, also when the URL names one that does not exist', () => {
    expect(pickBar(undefined)).toBe('balanced')
    expect(pickBar('certain')).toBe('balanced')
    expect(pickBar('more')).toBe('more')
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
  it('says when the change came, and how far the two images moved', () => {
    const t = describeHotspot(hotspot()).map((s) => s.replace(/\u00a0/g, ' ')) // a date never breaks across lines
    expect(t).toEqual([
      '6.7 ha. The change came between 1 Feb 2020 and 1 Feb 2022.',
      'From the first date to the last, the optical image changed 3.0 times as much here as is usual on this site, and the radar image 14 times.',
    ])
  })

  it('says so when its pixels do not agree on the kind of change', () => {
    expect(describeHotspot(hotspot({ same_kind: 0.56 }))[1]).toBe('Its pixels do not all agree: 56% of those that switched went from agriculture to urban.')
  })

  it('reports Dynamic World with the limits of the evaluation, and nothing without its labels', () => {
    expect(secondOpinion(hotspot())?.word).toBe('changed too')
    expect(secondOpinion(hotspot({ dw: { sure: 0.3, changed: 0.49 } }))?.word).toBe('no change')
    expect(secondOpinion(hotspot({ dw: { sure: 0.29, changed: 1 } }))?.word).toBe('not sure')
    expect(secondOpinion(hotspot({ dw: { sure: 0, changed: null } }))?.word).toBe('not sure')
    expect(secondOpinion(hotspot({ dw: null }))).toBeNull()
  })

  it('formats hectares with sensible precision', () => {
    expect(fmtHa(0.163)).toBe('0.16\u00a0ha')
    expect(fmtHa(4.27)).toBe('4.3\u00a0ha')
    expect(fmtHa(477.26)).toBe('477\u00a0ha')
  })

  it('filters by kind of change and keeps the order of the list', () => {
    const hs = [hotspot({ rank: 1 }), hotspot({ rank: 2, kind: 'water' }), hotspot({ rank: 3 })]
    expect(filterHotspots(hs, new Set())).toBe(hs)
    expect(filterHotspots(hs, new Set(['urban'])).map((h) => h.rank)).toEqual([1, 3])
  })

  it('writes a CSV that says what it is and quotes awkward cells', () => {
    const csv = hotspotsCsv([hotspot({ previous_class: 'A, "B"' })], { aoi: 'mandya_city', dates: ['2018-02-01', '2024-02-01'], from: 0.3 })
    const lines = csv.trimEnd().split('\n')
    expect(lines[0]).toMatch(/^# .*mandya_city.*likelihood of change of 30% or more\. Agreement with Dynamic World, not ground truth\.$/)
    expect(lines[1].split(',')[0]).toBe('rank')
    expect(lines).toHaveLength(3)
    expect(lines[2]).toContain('"A, ""B"""')
    expect(lines[2]).toContain(',2020-02-01,2022-02-01,76.9037,12.5117,')
    expect(lines[2]).toContain('changed too')
    expect(lines[2]).toContain(',Agriculture > Agriculture > Urban,')
    expect(lines[2].endsWith(sharperImages(hotspot())!)).toBe(true) // no comma in it, so it needs no quotes
  })

  it('opens sharper images of the same spot, near enough to see houses and far enough to hold the box', () => {
    const at = (h: Parameters<typeof sharperImages>[0]) => new URLSearchParams(new URL(sharperImages(h)!).hash.slice(1)).get('mapCenter')
    expect(at(hotspot())).toBe('76.90370,12.51170,17')
    expect(at(hotspot({ bounding_box: [0, 0, 59, 10] }))).toBe('76.90370,12.51170,16')
    expect(at(hotspot({ bounding_box: [0, 0, 10, 200] }))).toBe('76.90370,12.51170,15')
    expect(new URL(sharperImages(hotspot())!).host).toBe('livingatlas.arcgis.com')
    expect(sharperImages(hotspot({ lonlat: null }))).toBeNull()
  })

  it('joins legend entries to their share, in legend order, with null for a missing share', () => {
    const legend = [
      { id: '15', label: '15 to 30%', color: '#000' },
      { id: '30', label: '30 to 50%', color: '#fff' },
    ]
    expect(legendShares(legend, [{ id: '30', fraction: 0.2 }]).map((x) => x.fraction)).toEqual([null, 0.2])
  })
})

describe('a hotspot on the map', () => {
  it('is found by a click: the smallest box around the pixel wins, and a miss finds none', () => {
    const big = hotspot({ rank: 7, bounding_box: [0, 0, 100, 100] })
    const small = hotspot({ rank: 8, bounding_box: [40, 40, 50, 50] })
    expect(hotspotAt([big, small], 45, 45)?.rank).toBe(8)
    expect(hotspotAt([big, small], 10, 90)?.rank).toBe(7)
    expect(hotspotAt([big, small], 200, 5)).toBeUndefined()
  })

  it('stays picked under another setting when one lies in the same place there', () => {
    const picked = hotspot({ rank: 5, centre: [45, 45] })
    const larger = hotspot({ rank: 2, bounding_box: [30, 30, 60, 60] })
    const elsewhere = hotspot({ rank: 1, bounding_box: [200, 200, 210, 210] })
    expect(stillThere([elsewhere, picked], picked)).toBe(picked)
    expect(stillThere([elsewhere, larger], picked)).toBe(larger)
    expect(stillThere([elsewhere], picked)).toBeUndefined()
    expect(stillThere([elsewhere], null)).toBeUndefined()
  })

  it('is boxed by a picture of the whole site, so that the box lies where the hotspot is', () => {
    const svg = decodeURIComponent(boxPicture([272, 107, 281, 112], [447, 439], 3).replace('data:image/svg+xml,', ''))
    expect(svg).toContain('viewBox="0 0 439 447"') // width first
    expect(svg).toContain('x="104" y="269" width="12" height="16"') // 6 x 10 pixels and 3 of air on each side
    expect(svg.match(/<rect /g)).toHaveLength(2)
  })
})
