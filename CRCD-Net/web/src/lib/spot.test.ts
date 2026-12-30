import { describe, expect, it } from 'vitest'
import type { Aoi, ChangeResult, CompareResult, MethodResult, ProvenanceResult } from './api'
import { layerChoices } from './layers'
import { changeSpot, entryAt, explorerSpot, provenanceSpot, runsOf, type KeyEntry } from './spot'

const classes = [
  { name: 'Forest', color: '#2ca02c' },
  { name: 'Urban', color: '#d62728' },
]
const [forest, urban]: KeyEntry[] = classes.map((c) => ({ label: c.name, color: c.color }))
const plain = (rows: { name: string; value: string }[]) => rows.map((r) => `${r.name}: ${r.value}`.replace(/\u00a0/g, ' '))

describe('the value of a pixel', () => {
  // two columns, two rows: Forest, Urban / clear, a colour that is in no key
  const picture = { width: 2, height: 2, data: new Uint8ClampedArray([44, 160, 44, 255, 213, 40, 41, 200, 40, 40, 40, 0, 9, 9, 9, 255]) }
  it('is the entry of the key with its colour', () => {
    expect(entryAt(picture, 0.2, 0.2, [forest, urban])).toBe(forest)
    expect(entryAt(picture, 0.7, 0.2, [forest, urban])).toBe(urban) // a step off, as half-clear pixels come back
    expect(entryAt(picture, 0.2, 0.7, [forest, urban])).toBeNull()
    expect(entryAt(picture, 0.999, 0.999, [forest, urban])).toBeNull()
    expect(entryAt(picture, 1, 0, [forest, urban])).toBe(urban) // the far edge belongs to the last column
  })
})

describe('what a place says', () => {
  it('on Provenance: how likely a change is, and the classes with the years they held', () => {
    const dates = ['2018-02-01', '2020-02-01', '2022-02-01', '2024-02-01']
    expect(plain(runsOf(dates, [forest, forest, urban, urban]))).toEqual(['2018 to 2020: Forest', '2022 to 2024: Urban'])
    expect(plain(runsOf(dates, [forest, null, urban, forest]))).toEqual(['2018: Forest', '2020: no data', '2022: Urban', '2024: Forest'])
    expect(plain(runsOf(['2024-02-01', '2024-06-26'], [urban, urban]))).toEqual(['1 Feb 2024 to 26 Jun 2024: Urban']) // years would not tell them apart

    const likely = { id: '50', label: '50 to 70%', color: '#f7b034' }
    const r = {
      frames: dates.map((date, i) => ({ date, images: { landcover: `/lc_${i}.png` } })),
      bars: { balanced: { maps: { likelihood: '/l.png' } } },
      legends: { likelihood: [likely] },
    } as unknown as ProvenanceResult
    const spot = provenanceSpot(r, 'balanced', classes)!
    expect(spot.plates.map((p) => p.url)).toEqual(['/l.png', '/lc_0.png', '/lc_1.png', '/lc_2.png', '/lc_3.png'])
    expect(plain(spot.rows([likely, forest, forest, urban, urban]))).toEqual(['Change: 50 to 70% likely', '2018 to 2020: Forest', '2022 to 2024: Urban'])
    expect(plain(spot.rows([null, urban, urban, urban, urban]))).toEqual(['Change: Under 30% likely', '2018 to 2024: Urban'])
    expect(spot.rows([null, null, null, null, null])).toEqual([]) // outside the image there is nothing to say
  })

  it('on Change: the class on either date', () => {
    const r = { settings: { d1: '2018-02-01', d2: '2024-02-01', source: 'dw' }, images: { t1: '/1.png', t2: '/2.png', change: '/c.png' } } as unknown as ChangeResult
    const spot = changeSpot(r, classes)
    expect(spot.plates.map((p) => p.url)).toEqual(['/1.png', '/2.png'])
    expect(plain(spot.rows([forest, urban]))).toEqual(['1 Feb 2018: Forest', '1 Feb 2024: Urban'])
    expect(plain(spot.rows([null, urban]))).toEqual(['1 Feb 2018: not labelled', '1 Feb 2024: Urban'])
    expect(spot.rows([null, null])).toEqual([])
  })

  it('on Explorer: Dynamic World, the method on show, and its doubt under the cloud', () => {
    const aoi = { aoi: 'site', dates: ['2024-02-01'], dw_dates: ['2024-02-01'] } as unknown as Aoi
    const method = (m: string, more: object = {}) => ({ method: m, status: 'ok', images: { filled: `/${m}.png`, landcover: `/${m}_lc.png`, ...more } }) as unknown as MethodResult
    const result = { settings: { aoi: 'site', date: '2024-02-01' }, reference: { input_cloudy: '/c.png', true_optical: '/t.png' }, methods: [method('multidate', { doubt: '/d.png' }), method('fusion')] } as unknown as CompareResult
    const doubt = [{ label: '10 to 25%', color: '#c4c6bf' }]
    const c = layerChoices(aoi, '2024-02-01', result)
    const spot = explorerSpot(c, 'cmp:fill:multidate', classes, doubt)!
    expect(spot.plates.map((p) => p.url)).toEqual(['/api/web/layer/site/2024-02-01/dw_labels.png', '/multidate_lc.png', '/d.png'])
    expect(plain(spot.rows([urban, forest, doubt[0]]))).toEqual(['Dynamic World: Urban', 'Multi‑date fill: Forest', 'Chance it is wrong: 10 to 25%'])
    expect(plain(spot.rows([null, forest, null]))).toEqual(['Dynamic World: not labelled', 'Multi‑date fill: Forest'])
    expect(explorerSpot(c, 'cmp:agree:fusion', classes, doubt)!.plates).toHaveLength(2) // its doubt was not measured
    expect(explorerSpot(c, 'cmp:true', classes)!.plates).toHaveLength(1)
    expect(explorerSpot(layerChoices({ ...aoi, dw_dates: [] }, '2024-02-01', null), 's2_rgb', classes)).toBeUndefined()
  })
})
