// Live areas: the client half of backend/web/live.py (box size, names, the spread of dates). The server checks all
// of it again; these only let the page say what is wrong before anything is sent.
import type { BBox, LiveLimits } from './api'
import { liveBox } from './format'
import { usualDay } from './season'

export const round4 = (x: number) => Math.round(x * 1e4) / 1e4

/** A typed centre point as [lat, lon], or null when a field is blank, not a number, or out of reach (latitude
 *  −56 to 84, where Sentinel‑2 has imagery; longitude −180 to 180). A typographic minus (−) is read as "-". */
export function parsePoint(lat: string, lon: string): [number, number] | null {
  const read = (s: string) => (s.trim() === '' ? NaN : Number(s.trim().replace(/^−/, '-')))
  const la = read(lat)
  const lo = read(lon)
  if (!Number.isFinite(la) || !Number.isFinite(lo) || la < -56 || la > 84 || Math.abs(lo) > 180) return null
  return [la, lo]
}

/** The box a live area's name encodes, [west, south, east, north] (liveNameOf read back), or null. */
export function boxOfName(name: string): BBox | null {
  const b = liveBox(name)
  return b ? [b.w, b.s, b.e, b.n] : null
}

/** (width, height) in km of [west, south, east, north] (equirectangular, as the server computes it). */
export function sideKm(b: BBox): [number, number] {
  const [w, s, e, n] = b
  const mid = (((s + n) / 2) * Math.PI) / 180
  return [(e - w) * 111.32 * Math.cos(mid), (n - s) * 110.574]
}

/** The box spanned by two corners given as [lng, lat], in either order, rounded to 4 decimals (~10 m). */
export function boxFrom(a: [number, number], b: [number, number]): BBox {
  return [round4(Math.min(a[0], b[0])), round4(Math.min(a[1], b[1])), round4(Math.max(a[0], b[0])), round4(Math.max(a[1], b[1]))]
}

/** A square of side ``km`` centred on a point (the August dashboard's "Point (quick)" made a 2 km box). */
export function boxAround(lat: number, lon: number, km: number): BBox {
  const dLat = km / 2 / 110.574
  const dLon = km / 2 / (111.32 * Math.cos((lat * Math.PI) / 180))
  return [round4(lon - dLon), round4(lat - dLat), round4(lon + dLon), round4(lat + dLat)]
}

/** Why the server would refuse this box (size only; the test-site check needs the server), or null. */
export function boxProblem(b: BBox | null, lim: LiveLimits): string | null {
  if (!b) return 'Draw a box on the map, or enter a centre point.'
  const [w, s, e, n] = b
  if (!(w < e) || !(s < n)) return 'The box has no area.'
  if (s < -56 || n > 84) return 'Sentinel‑2 covers 56° S to 84° N only.'
  const [x, y] = sideKm(b)
  if (Math.min(x, y) < lim.min_side_km) return `Each side must be at least ${lim.min_side_km} km. Draw a bigger box.`
  if (Math.max(x, y) > lim.max_side_km || x * y > lim.max_area_km2)
    return `Too large. Keep each side under ${lim.max_side_km} km and the area under ${lim.max_area_km2} km²: zoom in and draw a smaller box.`
  return null
}

/** Python's round(): halves go to the even neighbour, so the preview matches the server's dates exactly. */
function roundHalfEven(x: number): number {
  const f = Math.floor(x)
  const d = x - f
  if (Math.abs(d - 0.5) < 1e-9) return f % 2 === 0 ? f : f + 1
  return Math.round(x)
}

const DAY = 86_400_000
const SAME_DAY = 30
const toDay = (iso: string) => Date.UTC(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10))
const fromDay = (t: number) => new Date(t).toISOString().slice(0, 10)
const ISO = /^\d{4}-\d{2}-\d{2}$/

/** The same day `years` later; 29 February becomes the 28th where there is none. */
function yearsOn(iso: string, years: number): string {
  const day = `${+iso.slice(0, 4) + years}${iso.slice(4)}`
  return fromDay(toDay(day)) === day ? day : `${day.slice(0, 8)}28`
}

/** n dates from start to end inclusive (the same as backend/web/live.py spread_dates). Where the two lie whole years
 *  apart, to within SAME_DAY days, and there are enough years for it, the dates between fall on the same day of other
 *  years, so that no season passes for a change. Otherwise they are evenly spaced. */
export function spreadDates(start: string, end: string, n: number): string[] {
  if (!ISO.test(start) || !ISO.test(end) || n < 2) return []
  const a = toDay(start)
  const span = Math.round((toDay(end) - a) / DAY)
  const years = roundHalfEven(span / 365.25)
  if (years >= n - 1 && Math.abs(toDay(end) - toDay(yearsOn(start, years))) <= SAME_DAY * DAY)
    return Array.from({ length: n }, (_, i) => (i === n - 1 ? end : yearsOn(start, roundHalfEven((i * years) / (n - 1)))))
  return Array.from({ length: n }, (_, i) => fromDay(a + roundHalfEven((i * span) / (n - 1)) * DAY))
}

/** Why the server would refuse these dates, or null. */
export function datesProblem(start: string, end: string, n: number, lim: LiveLimits): string | null {
  if (!ISO.test(start) || !ISO.test(end)) return 'Pick a start and an end date.'
  if (start < lim.earliest || end > lim.latest) return `Dates must be between ${lim.earliest} and ${lim.latest}.`
  const days = Math.round((toDay(end) - toDay(start)) / DAY)
  const need = lim.min_gap_days * (n - 1)
  if (days < need) return `${n} dates need at least ${need} days between the start and the end.`
  return null
}

/** live_<south>_<west>_<north>_<east> (backend/web/live.py live_name): the same box always gets the same name. */
export function liveNameOf(b: BBox): string {
  const t = (x: number) => (x < 0 ? 'm' : '') + Math.abs(x).toFixed(4).replace('.', 'p')
  const [w, s, e, n] = b
  return `live_${[s, w, n, e].map(t).join('_')}`
}

/** Default dates: two years apart up to the latest there is, on the day most of the study's images are from (1 February),
 *  or on a summer day far in the north. */
export function defaultDates(lim: LiveLimits, lat?: number): { start: string; end: string } {
  const on = (y: number) => `${y}-${usualDay(lat)}`
  const y = +lim.latest.slice(0, 4)
  const last = on(y) <= lim.latest ? y : y - 1
  const first = last - 2 * (lim.n_dates.default - 1)
  const from = +lim.earliest.slice(0, 4)
  return { start: on(first) >= lim.earliest ? on(first) : on(on(from) >= lim.earliest ? from : from + 1), end: on(last) }
}

/** The real-cloud search window of a pulled area (backend/web/live.py parse_real_request): the last year up to the
 *  latest date, the default. */
export function defaultRealWindow(lim: LiveLimits): { start: string; end: string } {
  const y = +lim.latest.slice(0, 4)
  const start = `${y - 1}${lim.latest.slice(4)}`
  return { start: start < lim.earliest ? lim.earliest : start, end: lim.latest }
}

/** What is wrong with a real-cloud search window, or null: both dates, inside the limits, 30 days to 3 years. */
export function realWindowProblem(start: string, end: string, lim: LiveLimits): string | null {
  if (!ISO.test(start) || !ISO.test(end)) return 'Pick a start and an end date.'
  if (start < lim.earliest || end > lim.latest) return `Dates must be between ${lim.earliest} and ${lim.latest}.`
  const days = Math.round((toDay(end) - toDay(start)) / DAY)
  const r = lim.real ?? { min_days: 30, max_days: 3 * 366 }
  if (days < r.min_days) return `Search at least ${r.min_days} days.`
  if (days > r.max_days) return 'Search at most 3 years at a time.'
  return null
}
