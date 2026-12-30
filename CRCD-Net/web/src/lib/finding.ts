// The change reading on the Evaluation page: its record (GET /ablation) in sentences and in dots. Tested in pages/parts.test.tsx.
import type { TradeDot } from '../components/charts'
import type { ProvMeasured, ProvScore } from './api'
import { fmtInt, fmtPct, isNum } from './format'
import { BARS } from './provenance'

const pct = (x: number | null | undefined) => fmtPct(x ?? null, 0)
/** Sites that have to speak for a kind of change before a sentence quotes its share; the table lists the others with their count. */
const ENOUGH = 5

export function findingClaim(m: ProvMeasured): string | null {
  const [b, r] = [m.bars.balanced, m.rules]
  if (!isNum(b.right) || !isNum(r.right)) return null
  return `Of the ground the change reading shows, ${pct(b.right)} changed on Dynamic World’s maps too. The hand‑set rules it replaced were right for ${pct(r.right)}.`
}

/** One dot per setting: how much of what it shows is right against how much of what changed it finds. */
export function findingDots(m: ProvMeasured, reference: string): TradeDot[][] {
  const tip = (s: ProvScore): [string, string][] => [
    ['Of the site', fmtPct(s.share_of_site, 1)],
    ...(isNum(s.hotspots) ? ([['Hotspots a site', fmtInt(s.hotspots)], ['Hold up', pct(s.held)]] as [string, string][]) : []),
  ]
  const path = (bars: ProvMeasured['bars'], dates: string, two: boolean): TradeDot[] =>
    BARS.flatMap(({ id }) => {
      const s = bars[id]
      if (!isNum(s.right) || !isNum(s.found)) return []
      const at = `${100 * s.from}%`
      return [{ id: `${dates}-${id}`, x: s.found, y: s.right, label: at, side: two ? 'right' : 'left', name: `${at} likely or more, ${dates}`, color: s.color, shape: two ? 'diamond' : 'disc', tip: tip(s) }]
    })
  const one = (id: string, s: ProvScore, label: string, name: string): TradeDot[] =>
    isNum(s.right) && isNum(s.found) ? [{ id, x: s.found, y: s.right, label, name, side: 'left', color: reference, shape: 'disc', tip: tip(s) }] : []
  return [
    path(m.bars, 'all dates', false),
    m.two_dates ? path(m.two_dates.bars, 'first and last date', true) : [],
    one('maps', m.maps, 'two maps compared', 'The trained maps of two dates, compared'),
    one('rules', m.rules, 'hand‑set rules', 'The hand‑set rules of before'),
  ].filter((x) => x.length)
}

/** What the record says, each with the numbers it rests on. */
export function findingReadings(m: ProvMeasured): { title: string; text: string }[] {
  const out: { title: string; text: string }[] = []
  const { more, balanced } = m.bars
  const said = m.said_and_true.filter((x) => isNum(x.changed))
  const third = said.find((x) => Math.abs(x.from - 0.3) < 1e-6)
  const last = said[said.length - 1]
  if (third && last && last !== third) {
    const next = said[said.indexOf(third) + 1]
    // in every bin more had changed than its middle says
    const modest = said.every((x, i) => x.from < 0.1 || x.changed! >= (x.from + (said[i + 1]?.from ?? 1)) / 2)
    out.push({
      title: 'Its likelihood means something',
      text: `Where it says ${100 * third.from} to ${pct(next.from)}, ${pct(third.changed)} had changed; above ${pct(last.from)}, ${pct(last.changed)}.${modest ? ' If anything, it says too little.' : ''}`,
    })
  }
  if (isNum(balanced.found) && isNum(more.found) && isNum(m.rules.found)) {
    const beyond = m.beyond_swaps
    const swaps =
      beyond && isNum(beyond.swaps) && isNum(beyond.found.balanced) && isNum(beyond.found_swaps.balanced)
        ? ` ${pct(beyond.swaps)} of the change there is farmland turning into forest or back, and it shows ${pct(beyond.found_swaps.balanced)} of that; of all other change it shows ${pct(beyond.found.balanced)}.`
        : ''
    out.push({
      title: 'It misses most of the change',
      text: `From ${pct(balanced.from)} on it shows ${pct(balanced.found)} of what changed, from ${pct(more.from)} on ${pct(more.found)}.${swaps} The rules found ${pct(m.rules.found)}, by flagging ${pct(m.rules.share_of_site)} of the ground. It says where to look, not how much changed.`,
    })
  }
  if (isNum(balanced.held) && isNum(m.rules.held))
    out.push({ title: 'Its hotspots hold up', text: `In ${pct(balanced.held)} of them at least half of the ground had changed. For the rules’ hotspots it was ${pct(m.rules.held)}.` })
  const away = m.new_region
  if (away && isNum(away.bars.balanced.right))
    out.push({
      title: 'In a region it never saw it is right less often',
      text: `The ${away.sites} training sites were each read by networks that had never seen their region. Of the ground shown there ${pct(away.bars.balanced.right)} had changed, and ${pct(away.bars.balanced.found)} of the change was found. The rules were right for ${pct(away.rules.right)}.`,
    })
  const kind = (id: string) => {
    const x = m.kinds?.rows.find((k) => k.id === id)?.bars.balanced.right
    return x && x.sites >= ENOUGH ? x.share : null
  }
  const [swap, built, water] = [kind('swap'), kind('urban'), kind('water')]
  if (isNum(swap) && isNum(built) && swap < Math.min(built, water ?? 1))
    out.push({
      title: 'Farmland to forest is the kind to doubt',
      text: `In such a region ${pct(swap)} of the ground that seemed to swap between the two had changed, against ${pct(built)} for new built‑up land${isNum(water) ? ` and ${pct(water)} for water` : ''}. So in an area outside the study the Provenance page starts without such swaps.`,
    })
  const dates = m.claims.find((c) => c.id === 'ap_dates')
  if (dates && dates.verdict === 'noise' && isNum(balanced.same_date))
    out.push({ title: 'More dates tell when, not where', text: `They do not find more change than the first and the last date. They date it: for ${pct(balanced.same_date)} of the pixels both name the same first date.` })
  const still = m.sites - m.sites_with_change
  out.push({
    title: 'What is not known',
    text: `Dynamic World’s labels flicker, so some of what counts as change here is none on the ground, and the other way round. ${still > 0 ? `${still} of the ${m.sites} sites did not change at all. ` : ''}Places outside India and the Gulf were never tried.`,
  })
  return out
}
