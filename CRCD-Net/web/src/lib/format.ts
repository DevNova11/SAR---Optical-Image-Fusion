// Number and name formatting. Pure functions (unit-tested in format.test.ts).

const MINUS = '−'

export function isNum(x: unknown): x is number {
  return typeof x === 'number' && Number.isFinite(x)
}

/** 17.9412 -> "17.94° N"; -3.5 -> "3.50° S". The space is non-breaking, so the letter never stands on a line alone. */
export function fmtLat(lat: number | null | undefined, digits = 2): string {
  if (!isNum(lat)) return '—'
  return `${Math.abs(lat).toFixed(digits)}°\u00a0${lat >= 0 ? 'N' : 'S'}`
}

export function fmtLon(lon: number | null | undefined, digits = 2): string {
  if (!isNum(lon)) return '—'
  return `${Math.abs(lon).toFixed(digits)}°\u00a0${lon >= 0 ? 'E' : 'W'}`
}

/** Fixed decimals with a real minus sign; '—' for missing values. */
export function fmtNum(x: number | null | undefined, digits = 2): string {
  if (!isNum(x)) return '—'
  const s = Math.abs(x).toFixed(digits)
  return x < 0 && Number(s) !== 0 ? `${MINUS}${s}` : s
}

/** Signed: +0.41, −0.02, ±0.00 never shows a sign. Optional unit with a thin space. */
export function fmtSigned(x: number | null | undefined, digits = 2, unit = ''): string {
  if (!isNum(x)) return '—'
  const s = Math.abs(x).toFixed(digits)
  const sign = Number(s) === 0 ? '' : x > 0 ? '+' : MINUS
  return `${sign}${s}${unit ? ` ${unit}` : ''}`
}

/** "radar + optical" -> "Radar + optical", for a name that starts a table row. */
export const capital = (s: string) => s.charAt(0).toUpperCase() + s.slice(1)

/** The other way round, for a name inside a sentence: "Cloudy image" -> "cloudy image"; "16 Jun 2024" stays. */
export const uncapital = (s: string) => s.charAt(0).toLowerCase() + s.slice(1)

/** A sentence whose numbers stay on one line with their unit, and the two ends of an interval with each other. */
export const keepUnits = (s: string) => s.replace(/(\d) (?=(?:dB|mIoU|km|m|s)\b)/g, '$1\u00a0').replace(/(\[[+−]?[\d.]+,) (?=[+−]?[\d.]+\])/g, '$1\u00a0')

/** 0.253 -> "25%"; digits for "25.3%". */
export function fmtPct(x: number | null | undefined, digits = 0): string {
  if (!isNum(x)) return '—'
  return `${(x * 100).toFixed(digits)}%`
}

/** A share in whole percent that never rounds up to all or down to nothing: 0.997 -> "over 99%", 0.003 -> "under 1%". */
export function fmtMost(x: number | null | undefined): string {
  if (!isNum(x) || x <= 0 || x >= 1) return fmtPct(x)
  return x >= 0.995 ? 'over 99%' : x < 0.005 ? 'under 1%' : fmtPct(x)
}

/** Signed percentage points: 0.031 -> "+3.1 pp". */
export function fmtPp(x: number | null | undefined, digits = 1): string {
  if (!isNum(x)) return '—'
  return fmtSigned(x * 100, digits, 'pp')
}

export function fmtCI(ci: [number, number] | null | undefined, digits = 2): string {
  if (!ci || !isNum(ci[0]) || !isNum(ci[1])) return '—'
  return `[${fmtSigned(ci[0], digits)}, ${fmtSigned(ci[1], digits)}]`
}

export function fmtP(p: number | null | undefined): string {
  if (!isNum(p)) return '—'
  if (p < 0.001) return '< 0.001'
  return p.toFixed(p < 0.01 ? 3 : 2)
}

export function fmtInt(x: number | null | undefined): string {
  if (!isNum(x)) return '—'
  return Math.round(x).toLocaleString('en-US')
}

/** "4.4 × 4.5 km", never split across lines; a side under 1 km shows that it is ("0.96"), one over 100 km no decimals. */
export function fmtSides(ew: number, ns: number): string {
  const side = (x: number) => (x >= 100 ? fmtInt(x) : x.toFixed(x < 1 ? 2 : 1))
  return `${side(ew)}\u00a0×\u00a0${side(ns)}\u00a0km`
}

export function fmtSeconds(x: number | null | undefined): string {
  if (!isNum(x)) return '—'
  if (x < 1) return `${Math.round(x * 1000)} ms`
  if (x < 90) return `${x.toFixed(1)} s`
  if (x < 5400) return `${Math.round(x / 60)} min`
  return `${(x / 3600).toFixed(1)} h`
}

const SMALL = new Set(['of', 'and', 'the'])

function customSite(name: string): { lat: number; lon: number } | null {
  const m = /^custom_(m?)(\d+)p(\d+)_(m?)(\d+)p(\d+)$/.exec(name)
  if (!m) return null
  return { lat: Number(`${m[2]}.${m[3]}`) * (m[1] ? -1 : 1), lon: Number(`${m[5]}.${m[6]}`) * (m[4] ? -1 : 1) }
}

const siteLabel = (c: { lat: number; lon: number }, digits: number) => `Site ${fmtLat(c.lat, digits)} ${fmtLon(c.lon, digits)}`
const LABELS = new Map<string, string>()

/** Give each custom site the fewest decimals (2, then 3, then 4) at which no two sites share a label, so two sites
 *  0.0004° apart never read as the same place. prettyAoi uses these labels; call it whenever the site list loads. */
export function registerAoiNames(names: string[]): void {
  LABELS.clear()
  const sites = names.map((n) => ({ n, c: customSite(n), d: 2 })).filter((x) => x.c)
  for (let round = 0; round < 3; round++) {
    const byLabel = new Map<string, typeof sites>()
    for (const s of sites) {
      const l = siteLabel(s.c!, s.d)
      byLabel.set(l, [...(byLabel.get(l) ?? []), s])
    }
    let clash = false
    for (const group of byLabel.values()) {
      if (group.length < 2) continue
      clash = true
      for (const s of group) s.d = Math.min(4, s.d + 1)
    }
    if (!clash) break
  }
  for (const s of sites) LABELS.set(s.n, siteLabel(s.c!, s.d))
}

/** A live area's box from its name: live_<south>_<west>_<north>_<east> (backend/web/live.py live_name). */
export function liveBox(name: string): { s: number; w: number; n: number; e: number } | null {
  const m = /^live_(m?\d+p\d+)_(m?\d+p\d+)_(m?\d+p\d+)_(m?\d+p\d+)$/.exec(name)
  if (!m) return null
  const num = (t: string) => Number(t.replace(/^m/, '-').replace('p', '.'))
  return { s: num(m[1]), w: num(m[2]), n: num(m[3]), e: num(m[4]) }
}

/** "telangana_rural" -> "Telangana Rural"; "custom_18p6600_81p2000" -> "Site 18.66° N 81.20° E" (more decimals only
 *  where two registered sites would otherwise share a label); "dubai_islands_v2" -> "Dubai Islands" (the export's
 *  version is ours to know);
 *  "live_17p4150_78p4650_17p4350_78p4900" -> "Area 17.425° N 78.478° E" (a live area, by its centre). */
export function prettyAoi(name: string): string {
  const known = LABELS.get(name)
  if (known) return known
  const b = liveBox(name)
  if (b) return `Area ${fmtLat((b.s + b.n) / 2, 3)} ${fmtLon((b.w + b.e) / 2, 3)}`
  const c = customSite(name)
  if (c) return siteLabel(c, 2)
  return name
    .split('_')
    .filter((w) => w && !/^v\d+$/.test(w))
    .map((w, i) => (i > 0 && SMALL.has(w) ? w : w[0].toUpperCase() + w.slice(1)))
    .join(' ')
}

export const LEVEL_LABELS: Record<string, string> = {
  low_10: '10% cloud',
  headline_25: '25% cloud',
  medium_30: '30% cloud',
  high_60: '60% cloud',
}

export function levelLabel(level: string): string {
  return LEVEL_LABELS[level] ?? level.replace(/_/g, ' ')
}

/** "2024-02-01" -> "1 Feb 2024" (UTC, no locale surprises). The spaces are non-breaking, so a date never splits
 *  across two lines ("1 Feb 2016 and 1 / Feb 2023" in a wrapped heading). */
export function fmtDate(iso: string): string {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso)
  if (!m) return iso
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
  return `${Number(m[3])}\u00a0${months[Number(m[2]) - 1]}\u00a0${m[1]}`
}

/** Days from a cloudy date to its clear reference: -5 -> "5 days earlier", 1 -> "1 day later", 0 -> "same day". */
export function fmtGap(days: number | null | undefined): string {
  if (typeof days !== 'number' || !Number.isFinite(days)) return 'date gap unknown'
  if (days === 0) return 'same day'
  const n = Math.abs(Math.round(days))
  return `${n}\u00a0day${n === 1 ? '' : 's'} ${days < 0 ? 'earlier' : 'later'}`
}

/** The same for dates far apart, in months or years: -2191 -> "6 years earlier", 250 -> "8 months later". */
export function fmtFar(days: number): string {
  const months = Math.round(Math.abs(days) / 30.44)
  if (months < 3) return fmtGap(days)
  const many = months < 24 ? `${months}\u00a0months` : `${Math.round((Math.abs(days) / 365.25) * 2) / 2}\u00a0years`
  return `${many} ${days < 0 ? 'earlier' : 'later'}`
}

/** Days from one date to another: ('2024-06-26', '2024-06-16') -> -10. */
export const daysBetween = (from: string, to: string) => Math.round((Date.parse(to) - Date.parse(from)) / 86_400_000)

/** Approximate ground size of a WGS84 bbox in km (east-west x north-south). */
export function bboxKm(b: [number, number, number, number] | null | undefined): [number, number] | null {
  if (!b) return null
  const [s, w, n, e] = b
  const lat = ((s + n) / 2) * (Math.PI / 180)
  return [(e - w) * 111.32 * Math.cos(lat), (n - s) * 110.57]
}

/** An area in km², digits by size: 0.0123 -> "0.012 km²"; 3.456 -> "3.46 km²"; 12.34 -> "12.3 km²"; not a number -> "—". */
export function fmtKm2(x: number | null | undefined): string {
  if (!isNum(x)) return '—'
  const a = Math.abs(x)
  return `${fmtNum(x, a < 0.1 ? 3 : a < 10 ? 2 : 1)} km²`
}
