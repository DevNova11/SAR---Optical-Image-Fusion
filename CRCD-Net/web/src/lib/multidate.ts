// The multi-date fill's saved scores in words and chart rows (Evaluation, Home). Pure, so it is unit-tested. Every
// sentence follows the numbers: where a gain is not clear, it says so.
import type { DateClaim, DrawnGain, MapScore, Multidate, MultidateRow, SiteGain } from './api'
import { fmtNum, fmtPct, fmtSigned, isNum } from './format'

/** The fill the Explorer runs, as the scoring names it. */
export const MULTIDATE = 'regression'
export const STUDY = 'study'

/** The ways of filling that say what the result rests on, in reading order. */
const PARTS: { id: string; label: string; sub?: string }[] = [
  { id: 'regression', label: 'Multi‑date fill', sub: 'every other clear date, and radar' },
  { id: 'regression_nosar', label: 'The same, without radar' },
  { id: 'regression_past', label: 'Only dates before the cloud' },
  { id: 'regression_1', label: 'Only the nearest date' },
  { id: 'nearest', label: 'The nearest date, copied' },
  { id: 'study', label: 'The study’s fill', sub: 'mean of 3 training runs' },
]

export interface PartRow {
  id: string
  label: string
  sub?: string
  gain: SiteGain
  psnr: number | null
  scenes: number | null
  of: number | null
}

export function partRows(md: Multidate | null | undefined, level: string): PartRow[] {
  const rows = md?.fill?.[level]?.rows ?? []
  return PARTS.flatMap((p) => {
    const r = rows.find((x) => x.id === p.id)
    return r && isNum(r.gain.value) ? [{ ...p, gain: r.gain, psnr: r.psnr, scenes: r.scenes_ahead, of: r.gain.n }] : []
  })
}

const rowOf = (rows: MultidateRow[] | undefined, id: string) => rows?.find((r) => r.id === id)
const interval = (g: SiteGain | undefined | null, d = 2) => (g?.ci && isNum(g.ci[0]) && isNum(g.ci[1]) ? ` [${fmtSigned(g.ci[0], d)}, ${fmtSigned(g.ci[1], d)}]` : '')
const db = (x: number | null | undefined) => `${fmtSigned(x, 2)} dB`
/** The interval over sites lies above zero. */
const clear = (g: SiteGain | undefined | null) => isNum(g?.ci?.[0]) && g.ci[0] > 0
const everyScene = (r: { scenes_ahead: number | null; gain: SiteGain }) => isNum(r.scenes_ahead) && r.scenes_ahead === r.gain.n

/** The sentence over the chart. */
export function multidateClaim(md: Multidate | null | undefined, level: string, levelName: string): string | null {
  const rows = md?.fill?.[level]?.rows
  const r = rowOf(rows, MULTIDATE)
  if (!r || !isNum(r.gain.value)) return null
  const study = rowOf(rows, STUDY)
  const against = study && isNum(study.gain.value) ? ` The study’s fill gains ${db(study.gain.value)}.` : ''
  if (!clear(r.gain)) return `At ${levelName} the multi‑date fill gains ${db(r.gain.value)} on the Gaussian fill, but its interval reaches zero.${against}`
  return `At ${levelName} the multi‑date fill comes ${fmtNum(r.gain.value)} dB closer to the true image than the Gaussian fill${
    everyScene(r) ? `, and closer on all ${r.gain.n} scenes` : isNum(r.scenes_ahead) ? `, and closer on ${r.scenes_ahead} of ${r.gain.n} scenes` : ''
  }.${against}`
}

/** What the empty borders of the exported scenes are worth here, where it is at least 0.1 dB either way. */
export function multidateBorder(md: Multidate | null | undefined, level: string): string | null {
  const kept = rowOf(md?.fill?.[level]?.rows, MULTIDATE)?.gain.value
  const without = rowOf(md?.fill_no_frame?.[level]?.rows, MULTIDATE)?.gain.value
  if (!isNum(kept) || !isNum(without) || Math.abs(kept - without) < 0.1) return null
  return `With the empty borders of the exported scenes marked as missing data the gain is ${fmtNum(without)} dB.`
}

/** 'semantics/weights/exp/c06_p2_balanced_s0.pt' -> 'c06_p2_balanced': the classifier without its training run. */
export function classifierFamily(path: string | null | undefined): string {
  return (path ?? '').split('/').pop()!.replace(/\.pt$/, '').replace(/_s\d+$/, '')
}

/** The land-cover section shows the study's classifier, the sections around it the app's. Where the two differ, a reader finds
 *  two scores for "the true image"; this says why. */
export function otherClassifier(md: Multidate | null | undefined, level: string, app: string, study: string): string | null {
  const of = (id: string) => md?.landcover?.[level]?.[app]?.find((r) => r.id === id)?.miou
  const [truth, open] = [of('true'), of('nofill')]
  if (!app || app === study || !isNum(truth) || !isNum(open)) return null
  return `The app runs another one, trained with the classes balanced, and the other sections quote that one: it reaches ${fmtNum(truth)} on the true image and ${fmtNum(open)} with no fill.`
}

/** What the chart cannot show, one reading each: real clouds, the land-cover map (with one classifier), ground that
 *  changed, radar's part. */
export function multidateReadings(md: Multidate | null | undefined, level: string, classifier = ''): { id: string; title: string; text: string }[] {
  const out: { id: string; title: string; text: string }[] = []
  const real = md?.real?.rows.find((r) => r.id === MULTIDATE)
  const apart = realRows(md).length > 0 // then real clouds have a part of their own
  if (!apart && real && isNum(real.gain.value)) {
    const study = isNum(real.study_psnr) && isNum(real.gaussian_psnr) ? `, against ${db(real.study_psnr - real.gaussian_psnr)} for the study’s fill` : ''
    out.push({
      id: 'real',
      title: 'Real clouds',
      text: `On ${real.gain.n} scenes with a real cloud it gains ${db(real.gain.value)}${interval(real.gain)}${study}. Clear dates near the image it is checked against are left out, because they could contain it.`,
    })
  }
  const map = mapSentence(md, level, classifier, !apart)
  if (map) out.push({ id: 'map', title: 'The land‑cover map', text: map })
  const rows = md?.fill?.[level]?.rows
  const all = rowOf(rows, MULTIDATE)
  const none = rowOf(rows, 'regression_nosar')
  const built = md?.change?.[level]?.[classifier]
  const found = (id: string) => built?.[id]?.urban_gain?.recall
  const [seen, truth] = [found(MULTIDATE), found('true')]
  if (all && isNum(all.changed)) {
    const recall = isNum(seen) && isNum(truth) ? ` Of the new built‑up ground, the map finds ${fmtPct(seen)} after the fill and ${fmtPct(truth)} on the true image.` : ''
    out.push({
      id: 'changed',
      title: 'Ground that changed',
      text: `Where the land cover is not what it was on the nearest other date, it ${all.changed > 0 ? `still gains ${db(all.changed)}` : `does not gain: ${db(all.changed)}`}.${recall}`,
    })
  }
  if (all && none && isNum(all.gain.value) && isNum(none.gain.value)) {
    const d = all.gain.value - none.gain.value
    const real = ours(md)?.radar // at the training sites
    const there = !real || !isNum(real.value) ? '' : ` Under real clouds at ${real.n_sites} sites radar adds ${stands(real) && real.value >= 0.1 ? `${fmtNum(real.value)} dB` : `nothing that counts (${db(real.value)})`}.`
    out.push({
      id: 'radar',
      title: 'Radar’s part',
      text: d >= 0.005 ? `Without radar it gains ${fmtNum(d)} dB less.${there} The other dates do nearly all of the work.` : `Without radar it does as well.${there} The other dates do the work.`,
    })
  }
  return out
}

const ours = (md: Multidate | null | undefined) => md?.real_more?.claims
const gainOf = (c: DateClaim): SiteGain => ({ value: c.value, ci: c.ci, n: c.n, n_sites: c.n_sites, sites_ahead: c.sites_ahead })
/** The study's rule stands behind the difference, or at least leans to it. */
const stands = (c: DateClaim | undefined) => c?.verdict === 'real' || c?.verdict === 'suggestive'

/** Whether a page may say that the map after the fill beats the open gap under real clouds: at least suggestive, and ahead at two
 *  thirds of the sites. Fixed before the scores were made (docs/experiments.md, section AF). */
const mapGains = (c: DateClaim) => stands(c) && isNum(c.value) && c.value > 0 && c.sites_ahead >= (2 / 3) * c.n_sites

/** Under real clouds: the validation sites, then the training sites scored after them, with the study's fill beside. Empty before
 *  the latter were scored. */
export function realRows(md: Multidate | null | undefined): { id: string; label: string; sub: string; gain: SiteGain; ahead: number | null }[] {
  const [dates, study] = [ours(md)?.gaussian, ours(md)?.study_away]
  if (!dates || !isNum(dates.value)) return []
  const val = md?.real?.rows.find((r) => r.id === MULTIDATE)
  const past = md?.real_more?.past
  return [
    ...(val && isNum(val.gain.value)
      ? [{ id: 'val', label: 'Multi‑date fill', sub: `${val.gain.n_sites} validation sites, ${val.gain.n} scenes`, gain: val.gain, ahead: val.scenes_ahead }]
      : []),
    { id: MULTIDATE, label: 'Multi‑date fill', sub: `${dates.n_sites} training sites, ${dates.n} scenes`, gain: gainOf(dates), ahead: dates.scenes_ahead },
    ...(past && isNum(past.value) ? [{ id: 'past', label: 'Only dates before the cloud', sub: `${past.n_sites} training sites, ${past.n} scenes`, gain: past, ahead: null }] : []),
    ...(study && isNum(study.value)
      ? [{ id: STUDY, label: 'The study’s fill', sub: 'trained without their region', gain: gainOf(study), ahead: study.scenes_ahead }]
      : []),
  ]
}

/** The sentence over those rows. */
export function realClaim(md: Multidate | null | undefined): string | null {
  const c = ours(md)?.gaussian
  if (!c || !isNum(c.value)) return null
  if (!clear(gainOf(c))) return `At the ${c.n_sites} training sites the multi‑date fill gains ${db(c.value)} on the Gaussian fill, but its interval reaches zero.`
  return `At the ${c.n_sites} training sites the multi‑date fill comes ${fmtNum(c.value)} dB closer than the Gaussian fill${isNum(c.scenes_ahead) ? `, and closer on ${c.scenes_ahead} of ${c.n} scenes` : ''}.`
}

/** What the chart of real clouds cannot show: how they are scored, whether the masks hold a cloud, the map, and where the fill loses. */
export function realReadings(md: Multidate | null | undefined): { title: string; text: string }[] {
  const c = ours(md)
  if (!c?.gaussian || !isNum(c.gaussian.value)) return []
  const { seen, thin, over_open_ground: open, behind = [] } = md!.real_more!
  const scale = isNum(open) && open < 0 ? ` Open ground differs between the two days as well: the fill is ${fmtNum(-open, 1)} dB further off than that.` : ''
  const out = [
    {
      title: 'How it is checked',
      text: `Nobody knows what lay under a real cloud, so the fill is compared with a clear image taken a few days away.${scale} Dates near that image are not used, because they could contain it.`,
    },
  ]
  if (thin && seen && isNum(thin.gain) && isNum(seen.gain))
    out.push({
      title: 'Some masks hold no cloud',
      text: `On ${thin.n} of the ${thin.n + seen.n} scenes the cloud mask lies on thin haze at most. The gain is ${db(thin.gain)} there and ${db(seen.gain)} where one can see the cloud.`,
    })
  const { map } = c
  if (map && isNum(map.a) && isNum(map.b))
    out.push({
      title: mapGains(map) ? 'The land‑cover map gains too' : 'The land‑cover map does not clearly gain',
      text: `After the fill it agrees with Dynamic World at ${fmtNum(map.a)} mIoU, with the gap left open at ${fmtNum(map.b)}. It leads at ${map.sites_ahead} of ${map.n_sites} sites${isNum(map.site_mean) ? ` and ${map.site_mean >= 0 ? 'gains' : 'loses'} ${fmtNum(Math.abs(map.site_mean))} at an average one` : ''}. The classifiers had not seen the region.`,
    })
  const [one] = behind
  if (one && isNum(one.gain)) {
    const what = one.cover && isNum(one.share) && one.share >= 0.9 ? `, nearly all of it ${COVER[one.cover].toLowerCase()},` : ''
    out.push({
      title: 'Where it loses',
      text: behind.length === 1 ? `At one site${what} the Gaussian fill comes ${fmtNum(-one.gain)} dB closer.` : `At ${behind.length} of ${c.gaussian.n_sites} sites the Gaussian fill comes closer.`,
    })
  }
  return out
}

/** What the fill's own estimate is worth, at one share of drawn cloud and under real clouds. Empty before it was scored. */
export function expectReadings(md: Multidate | null | undefined, level: string, levelName: string): { title: string; text: string }[] {
  const [e, real] = [md?.expect?.[level]?.all, md?.expect?.real?.all]
  if (!e || !isNum(e.miss)) return []
  const guess = isNum(e.guess) ? ` Guessing the mean of the other sites is ${fmtNum(e.guess, 1)} dB off.` : ''
  const out = [
    {
      title: 'Under drawn clouds it holds',
      text: `At ${levelName} the estimate is ${fmtNum(e.miss, 1)} dB off on average and within ${fmtNum(e.margin, 1)} dB on ${e.n_within} of ${e.n} scenes.${guess}`,
    },
  ]
  // the title says so only where it does: closer than a guess, and eight in ten within the margin
  if (e.n_within < 0.8 * e.n || (isNum(e.guess) && e.guess <= e.miss)) out[0].title = 'Under drawn clouds'
  const [there, sites] = [md?.real_more?.foretold_over, ours(md)?.gaussian?.n_sites]
  if (isNum(real?.lower))
    out.push({
      title: 'Under real clouds it cannot be checked',
      text: `There the measured value is ${fmtNum(Math.abs(real.lower), 1)} dB ${real.lower < 0 ? 'higher' : 'lower'} on average${
        isNum(there) && sites ? `, and ${fmtNum(Math.abs(there), 1)} dB ${there < 0 ? 'higher' : 'lower'} at ${sites} more sites` : ''
      }. The check image is from another day, so everything that changed in between counts as error of the fill.`,
    })
  return out
}

/** One dot a scene for the plot beside them: drawn clouds at this share, and real ones. */
export function expectDots(md: Multidate | null | undefined, level: string) {
  const of = (lv: string) => md?.expect?.[lv]?.all?.scenes ?? []
  const all = [...of(level), ...of('real')].flatMap((s) => [s.expected, s.measured])
  const domain: [number, number] = all.length ? [Math.floor(Math.min(...all) / 5) * 5, Math.ceil(Math.max(...all) / 5) * 5] : [0, 1]
  return { drawn: of(level), real: of('real'), domain, margin: md?.expect?.[level]?.all?.margin ?? null }
}
const REAL_LOWER = (x: number) => `Under real clouds the measured value is ${fmtNum(x, 1)} dB lower on average, but there the check image is from another day, and what changed counts as error.`

/** The same for the Explorer, where nothing is kept back to check a newest image. The scores that say how much its estimate
 *  is worth are those with an image of the same days, if it was filled with one (`near`), else those from earlier dates
 *  only. Null before they were made. */
export function expectWorth(md: Multidate | null | undefined, near = false): string | null {
  const drawn = near
    ? Object.values(md?.near ?? {})
    : Object.entries(md?.expect ?? {}).flatMap(([lv, s]) => (lv !== 'real' && s.past ? [s.past] : []))
  const sum = (f: (x: (typeof drawn)[number]) => number | null) => drawn.reduce((a, x) => a + (f(x) ?? NaN), 0)
  const [n, within] = [sum((x) => x.n), sum((x) => x.n_within)]
  if (!(n > 0) || !isNum(within)) return null
  const mean = sum((x) => (x.measured ?? NaN) * (x.n ?? NaN)) / n
  const lower = md?.expect?.real?.past?.lower
  return `On validation scenes with drawn clouds, filled ${near ? 'with an image of the same days' : 'from earlier dates'} as here, ${within} of ${n} estimates were within ${fmtNum(drawn[0].margin, 1)} dB of the measured value${
    isNum(mean) ? `, which was ${fmtNum(mean, 0)} dB on average` : ''
  }.${isNum(lower) && lower >= 0.5 ? ` ${REAL_LOWER(lower)}` : ''}`
}

/** '2 to 10 days', '2 to 6 months', '1.4 to 5.1 years': a range of days in the unit one would say it in. */
export function spanLabel(from: number, to: number): string {
  const [days, unit, digits] = to <= 60 ? [1, 'days', 0] : to <= 540 ? [30.4, 'months', 0] : [365.25, 'years', 1]
  const at = (d: number) => fmtNum(d / days, digits).replace(/\.0$/, '')
  return `${at(from)} to ${at(to)} ${unit}`
}

/** Dynamic World's classes as the main cover of a place. */
const COVER: Record<string, string> = { Forest: 'Forest', Agriculture: 'Farmland', Urban: 'Built‑up', 'Bare Land': 'Bare ground', Water: 'Water' }
const everywhere = (md: Multidate | null | undefined) => md?.elsewhere?.places.find((p) => p.name === 'all')

/** The places drawn by lot: all of them, with the study's fill beside it, then the multi-date fill by the main cover of the place. */
export function elsewhereRows(md: Multidate | null | undefined): { id: string; label: string; sub: string; gain: DrawnGain }[] {
  const all = everywhere(md)
  if (!all || !isNum(all.multidate.value)) return []
  const by = md!.elsewhere!.places.filter((p) => COVER[p.name] && isNum(p.multidate.value))
  return [
    { id: MULTIDATE, label: 'Multi‑date fill', sub: `${all.multidate.n_sites} places with a second date`, gain: all.multidate },
    ...(isNum(all.study.value) ? [{ id: STUDY, label: 'The study’s fill', sub: `all ${all.study.n_sites} places`, gain: all.study }] : []),
    ...by.map((p) => ({ id: p.name, label: COVER[p.name], sub: `multi‑date fill, ${p.multidate.n_sites} places`, gain: p.multidate })),
  ]
}

export function elsewhereClaim(md: Multidate | null | undefined): string | null {
  const g = everywhere(md)?.multidate
  if (!g || !isNum(g.value)) return null
  if (!clear(g)) return `With one other clear date the multi‑date fill gains ${db(g.value)} on the Gaussian fill there, but its interval reaches zero.`
  return `With one other clear date the multi‑date fill comes ${fmtNum(g.value)} dB closer to the true image there than the Gaussian fill, and closer on ${g.scenes_ahead} of ${g.n} scenes.`
}

/** One sentence for somebody about to fill a place of their own, where nothing can be scored beforehand. */
export function expectAnywhere(md: Multidate | null | undefined): string | null {
  const g = everywhere(md)?.multidate
  return clear(g) && isNum(g?.value) ? `At ${g.n_sites} places drawn by lot in South Asia and Arabia, one other clear date was enough for the multi‑date fill to gain ${fmtNum(g.value)} dB on the Gaussian fill.` : null
}

const lessOrAsMuch = (here: number, there: number) => (here < there ? 'Less than at the study’s sites' : 'As much as at the study’s sites')

/** What the chart of these places cannot show: why the gain is another one than on the validation sites, what our network does
 *  there, and whether the fill's own estimate holds. */
export function elsewhereReadings(md: Multidate | null | undefined): { title: string; text: string }[] {
  const e = md?.elsewhere
  const all = everywhere(md)
  if (!e || !all || !isNum(all.multidate.value)) return []
  const out: { title: string; text: string }[] = []
  const rows = md?.fill?.[e.level]?.rows
  const [there, one] = [rowOf(rows, MULTIDATE)?.gain.value, rowOf(rows, 'regression_1')?.gain.value]
  const [val, here] = [e.seasons?.validation, e.seasons?.drawn]
  if (isNum(there) && val && here && val.same > val.scenes / 2 && here.none > 0.9 * here.scenes)
    out.push({
      title: lessOrAsMuch(all.multidate.value, there),
      text: `There the fill gains ${db(there)} from up to three other dates${isNum(one) ? ` and ${db(one)} from the nearest alone` : ''}. On ${val.same} of the ${val.scenes} scenes all of them show the same time of year. Here it has one, from another part of the year.`,
    })
  const aside = e.aside
  if (aside && isNum(aside.value))
    out.push({
      title: 'On the places kept aside',
      text: `The fill’s settings were chosen on ${all.multidate.n_sites - aside.n_sites} of these places. On the ${aside.n_sites} kept aside for a last check it gains ${db(aside.value)}${interval(aside)}, closer on ${aside.scenes_ahead} of ${aside.n} scenes.`,
    })
  if (isNum(all.study.value))
    out.push({
      title: clear(all.study) ? 'The study’s fill gains here too' : 'The study’s fill gains little here',
      text: `${db(all.study.value)}${interval(all.study)} over the Gaussian fill, closer on ${all.study.scenes_ahead} of ${all.study.n} scenes. It has only radar and the ground around the gap to go by.`,
    })
  if (e.n > 0 && isNum(e.margin))
    out.push({
      title: e.n_within >= 0.8 * e.n ? 'Its own estimate holds' : 'Its own estimate is less sure here',
      text: `The PSNR it expects lay within ${fmtNum(e.margin, 1)} dB of the measured one on ${e.n_within} of ${e.n} scenes.`,
    })
  return out
}

/** What one more image adds to the fill where it shows the ground, by how far from the day it was taken. The first group is
 *  what the search for the newest image fetches (`near`); the training sites, scored later, come right after it. */
export function sameDaysRows(md: Multidate | null | undefined): { id: string; label: string; sub: string; pairs: number | null; gain: SiteGain; ahead: number | null; near: boolean }[] {
  const rows = (md?.near_across?.[SAME_DAYS_LEVEL] ?? [])
    .filter((g) => isNum(g.gain.value))
    .map((g) => ({ id: String(g.from), label: `${spanLabel(g.from, g.to)} away`, sub: `${g.gain.n} pairs of images`, pairs: g.gain.n, gain: g.gain, ahead: g.scenes_ahead, near: g.to <= 10 }))
  const [there, days] = [ours(md)?.near_shown, md?.real_more?.days]
  if (rows[0]?.near && there && isNum(there.value) && days)
    rows.splice(1, 0, {
      id: 'training',
      label: `${spanLabel(days[0], days[1])} away`,
      sub: `${there.n} pairs at ${there.n_sites} training sites`,
      pairs: there.n,
      gain: gainOf(there),
      ahead: there.scenes_ahead,
      near: true,
    })
  return rows
}
const SAME_DAYS_LEVEL = 'headline_25'

/** The sentence over those rows. Null before they were scored, or if an image of the same days adds nothing clear. */
export function sameDaysClaim(md: Multidate | null | undefined): string | null {
  const [near, ...others] = md?.near_across?.[SAME_DAYS_LEVEL] ?? []
  if (!near || near.to > 10 || !isNum(near.gain.value) || !clear(near.gain)) return null
  const far = others.filter((g) => g.from > 60 && isNum(g.gain.value))
  const most = Math.max(...far.map((g) => g.gain.value!))
  return `Where an image taken ${spanLabel(near.from, near.to)} away shows the ground, the fill comes ${fmtNum(near.gain.value)} dB closer.${
    far.length && most < 0.5 * near.gain.value ? ` One taken ${spanLabel(far[0].from, far[0].to).replace(/ to .* /, ' ')} away or more adds ${fmtNum(Math.max(0, most))} dB at most.` : ''
  }`
}

/** What those rows do not say: the whole gap, the image pasted in as it is, and what is not known. */
export function sameDaysReadings(md: Multidate | null | undefined): { title: string; text: string }[] {
  const [some, most] = [md?.near?.[SAME_DAYS_LEVEL], md?.near?.high_60]
  if (!some || !isNum(some.gain.value)) return []
  const scenes = (x: typeof some) => (isNum(x.scenes_ahead) ? `, on ${x.scenes_ahead} of ${x.n} scenes` : '')
  const more = most && isNum(most.gain.value) ? ` At 60% cloud it is ${db(most.gain.value)}${interval(most.gain)}${scenes(most)}.` : ''
  const there = ours(md) // at the training sites
  const again = isNum(there?.near?.value) && isNum(there.near_60?.value) ? ` At ${there.near.n_sites} training sites the two are ${db(there.near.value)} and ${db(there.near_60.value)}.` : ''
  const out = [
    {
      title: 'Over the whole gap',
      text: `Such an image is cloudy too and shows ${fmtPct(some.shown)} of the hidden ground here. Over the whole gap the gain at 25% cloud is ${db(some.gain.value)}${interval(some.gain)}${scenes(some)}.${more}${again}`,
    },
  ]
  if (isNum(some.copied.value) && some.copied.value < 0)
    out.push({
      title: 'It has to be fitted first',
      text: `Pasted in as it is, the same image comes ${fmtNum(-some.copied.value)} dB short of the fill without it${
        isNum(there?.near_copied?.value) && there.near_copied.value < 0 ? `, and ${fmtNum(-there.near_copied.value)} dB at the training sites` : ''
      }: another day has another light.`,
    })
  const all = md?.several?.[SAME_DAYS_LEVEL]
  if (all && isNum(all.lead) && all.lead > 0)
    out.push({
      title: 'Several help more than one',
      text: `All images of these days go into the fill at once. That came ${fmtNum(all.lead)} dB closer than the clearest of them alone, on ${all.images_ahead} of ${all.images} images. They are from ${all.places} places only.`,
    })
  const few = (md?.near_across?.[SAME_DAYS_LEVEL] ?? []).find((g) => g.to <= 60 && g.from > 10)
  const unknown = [
    ...(few ? [`Only ${few.gain.n} pairs of images lie ${spanLabel(few.from, few.to)} apart, too few to say where the gain ends.`] : []),
    ...(there?.near ? [] : [`The ${some.n} scenes come from ${some.gain.n_sites} sites.`]),
  ]
  if (unknown.length) out.push({ title: 'What is not known', text: unknown.join(' ') })
  return out
}

/** What is left when the other dates are cloudy as well; without that check, what the scores above rest on. */
export function cloudyReading(md: Multidate | null | undefined): { title: string; text: string } {
  const at = (lv: string) => md?.cloudy?.[lv]?.gain
  const [some, most] = [at('headline_25'), at('high_60')]
  const habit = 'The other dates are mostly from the same month of other years, so a place that changes fast will gain less.'
  if (!some || !isNum(some.value))
    return { title: 'The easy part of the problem', text: `The other dates are clear images. A place that is rarely clear will gain less. ${habit}` }
  const more = most && isNum(most.value) ? `, and with at least 60% of each ${db(most.value)}${interval(most)}` : ''
  return {
    title: 'If the other dates are cloudy too',
    text: `Every other date above is clear. With at least a quarter of each under cloud as well, the gain at 25% cloud is ${db(some.value)}${interval(some)}${more}. ${habit}`,
  }
}

/** The ways to a land-cover map under the cloud, those that start from Dynamic World's maps of other dates first. */
const MAPS: { id: string; label: string; sub?: string; group: 'old' | 'own' }[] = [
  { id: 'updated', label: 'Updated map', sub: 'corrected by today’s radar and fill', group: 'old' },
  { id: 'old', label: 'Those maps alone', sub: 'averaged, nearer dates count more', group: 'old' },
  { id: 'copied', label: 'The nearest date’s map, copied', group: 'old' },
  { id: 'fill', label: 'After the multi‑date fill', group: 'own' },
  { id: 'nofill', label: 'With the gap left open', group: 'own' },
  { id: 'true', label: 'On the true image', group: 'own' },
]

export interface MapRow {
  id: string
  label: string
  sub?: string
  group: 'old' | 'own'
  /** mIoU at 25% and 60% drawn cloud, under real clouds, and at 25% with earlier dates only */
  miou: { low: number | null; high: number | null; real: number | null; past: number | null }
}

const mapAt = (md: Multidate | null | undefined, id: string, level = 'headline_25', dates: 'all' | 'past' = 'all'): MapScore | undefined => md?.map?.[level]?.[dates]?.maps[id]

export function updatedRows(md: Multidate | null | undefined): MapRow[] {
  const m = (id: string, level?: string, dates?: 'all' | 'past') => mapAt(md, id, level, dates)?.miou ?? null
  return MAPS.filter((p) => isNum(m(p.id))).map((p) => ({ ...p, miou: { low: m(p.id), high: m(p.id, 'high_60'), real: m(p.id, 'real'), past: m(p.id, 'headline_25', 'past') } }))
}

/** The sentence over that table. Null before it was scored. */
export function updatedClaim(md: Multidate | null | undefined): string | null {
  const [up, fill, old] = ['updated', 'fill', 'old'].map((id) => mapAt(md, id))
  if (!isNum(up?.miou) || !isNum(fill?.miou)) return null
  const lead = (x: MapScore | undefined) => isNum(x?.updated_minus?.ci?.[0]) && x.updated_minus.ci[0] > 0
  const first = `Under 25% cloud the updated map ${lead(fill) ? 'agrees better with Dynamic World than' : 'does not clearly agree better with Dynamic World than'} our own map after the multi‑date fill: ${fmtNum(up.miou)} against ${fmtNum(fill.miou)} mIoU.`
  if (!isNum(old?.miou)) return first
  const adds = old.updated_minus?.value // 0.02: twice the study's smallest difference that counts
  return `${first} The other dates’ maps alone reach ${fmtNum(old.miou)}${lead(old) && isNum(adds) && adds >= 0.02 ? '' : ', so today’s images add little to them'}.`
}

/** What the table cannot say by itself. */
export function updatedReadings(md: Multidate | null | undefined): { id: string; title: string; text: string }[] {
  const [up, fill] = [mapAt(md, 'updated'), mapAt(md, 'fill')]
  const [day, dayOld] = ['updated', 'old'].map((id) => mapAt(md, id, 'headline_25', 'past'))
  const out = [
    {
      id: 'self',
      title: 'Checked against itself',
      text: 'The maps it starts from and the reference are one product on different dates. A mistake that Dynamic World makes every year counts as agreement here, so a high score says less about the ground than it seems to.',
    },
  ]
  if (isNum(up?.found) && isNum(up.right) && isNum(fill?.found) && isNum(fill.right))
    out.push({
      id: 'changed',
      title: 'Ground that changed',
      text: `Of the ground whose class is not what it was on the nearest other date, the updated map finds ${fmtPct(up.found)} and our map after the fill ${fmtPct(fill.found)}. Of what they call changed, ${fmtPct(up.right)} and ${fmtPct(fill.right)} is right.`,
    })
  if (isNum(day?.miou) && isNum(dayOld?.miou))
    out.push({
      id: 'past',
      title: 'On the day itself',
      text: `Later dates do not exist yet when a cloudy image arrives. From earlier dates only, the updated map agrees at ${fmtNum(day.miou)} and those maps alone at ${fmtNum(dayOld.miou)}.${
        isNum(day.found) ? ` It then finds ${fmtPct(day.found)} of the ground that changed.` : ''
      }`,
    })
  const { updated, old } = ours(md) ?? {} // at the training sites
  if (updated && old && isNum(updated.a) && isNum(updated.b) && isNum(old.b)) {
    const adds = old.site_mean
    out.push({
      id: 'sites',
      title: 'Under real clouds at more sites',
      text: `At ${updated.n_sites} training sites the updated map agrees at ${fmtNum(updated.a)}, those maps alone at ${fmtNum(old.b)} and our map after the fill at ${fmtNum(updated.b)}.${
        isNum(adds) ? (Math.abs(adds) < 0.01 ? ' At an average site today’s images add next to nothing to those maps.' : ` At an average site today’s images ${adds > 0 ? 'add' : 'cost'} ${fmtNum(Math.abs(adds))}.`) : ''
      }`,
    })
  }
  return out
}

export type HomeRow = { id: string; label: string; sub: string; value: number; ci: [number, number] | null }

/** Home's chart: the multi-date fill under drawn clouds, under real ones (the validation sites, then the training sites scored
 *  later) and at the places drawn by lot, to stand above the fusion fill's rows. */
export function homeDateRows(md: Multidate | null | undefined, level = 'headline_25'): HomeRow[] {
  const row = (id: string, label: string, g: SiteGain | undefined): HomeRow[] =>
    g && isNum(g.value)
      ? [{ id, label, sub: isNum(g.n) ? `${g.n} scenes` : '', value: g.value, ci: g.ci && isNum(g.ci[0]) && isNum(g.ci[1]) ? [g.ci[0], g.ci[1]] : null }]
      : []
  const more = ours(md)?.gaussian
  return [
    ...row('dates-val', 'Multi‑date fill, drawn clouds', rowOf(md?.fill?.[level]?.rows, MULTIDATE)?.gain),
    ...row('dates-real', 'Multi‑date fill, real clouds', md?.real?.rows.find((r) => r.id === MULTIDATE)?.gain),
    ...row('dates-real-more', 'Multi‑date fill, real clouds, more sites', more && gainOf(more)).map((r) => ({ ...r, sub: `${r.sub} at ${more!.n_sites} training sites` })),
    ...row('dates-lot', 'Multi‑date fill, places drawn by lot', everywhere(md)?.multidate).map((r) => ({ ...r, sub: `${r.sub}, one other date` })),
  ]
}

/** The fusion fill at the same places, for the same chart. */
export function homeLotRow(md: Multidate | null | undefined): HomeRow[] {
  const g = everywhere(md)?.study
  if (!g || !isNum(g.value)) return []
  return [{ id: 'lot', label: 'Fusion fill, places drawn by lot', sub: `${g.n} scenes, mean of three runs`, value: g.value, ci: g.ci && isNum(g.ci[0]) && isNum(g.ci[1]) ? [g.ci[0], g.ci[1]] : null }]
}

/** Do both fills keep their gain where nobody chose the place? Null before that was scored, or where one does not. */
export function homeLotSentence(md: Multidate | null | undefined): string | null {
  const all = everywhere(md)
  if (!all || !clear(all.study) || !clear(all.multidate)) return null
  return `At ${all.study.n_sites} places drawn by lot in South Asia and Arabia the fusion fill gains ${fmtNum(all.study.value)} dB. At the ${all.multidate.n_sites} of them with a second date the multi‑date fill gains ${fmtNum(all.multidate.value)} dB.`
}

/** What the other dates are worth against the study's fill, and what they cannot do. Null before it was scored. */
export function homeDateFinding(md: Multidate | null | undefined): { id: string; title: string; text: string } | null {
  const over = md?.real?.rows.find((r) => r.id === MULTIDATE)?.over_study
  if (!over || !isNum(over.value)) return null
  const more = over.value > 0
  const there = ours(md)?.study // the fusion fill as it is: these sites were among those it was trained on
  const also = !there || !isNum(there.value) ? '' : clear(gainOf(there)) ? `, and ${fmtNum(there.value)} dB closer at ${there.n_sites} more sites` : `. At ${there.n_sites} more sites the lead is not settled`
  return {
    id: 'dates',
    title: clear(over) ? 'Other dates help most' : 'Whether other dates help more is not settled',
    text: `Under real clouds the multi‑date fill comes ${fmtNum(Math.abs(over.value))} dB ${more ? 'closer' : 'less close'} than the fusion fill${interval(over)}${also}. It needs clear images of the same place, and it can miss ground that changed.`,
  }
}

/** Does the land-cover map gain from the multi-date fill? Null where that was not scored. */
export function homeMapFinding(md: Multidate | null | undefined, classifier = '', level = 'headline_25'): { id: string; title: string; text: string } | null {
  const text = mapSentence(md, level, classifier)
  if (!text) return null
  const [up, old, own, open] = ['updated', 'old', 'fill', 'nofill'].map((id) => mapAt(md, id, level))
  if (isNum(up?.miou) && isNum(own?.miou) && isNum(own.updated_minus?.ci?.[0]) && own.updated_minus.ci[0] > 0)
    return {
      id: 'landcover',
      title: 'The best land-cover map starts from other dates',
      text: `Dynamic World’s maps of other dates agree with today’s at ${isNum(old?.miou) ? `${fmtNum(old.miou)} mIoU, and at ${fmtNum(up.miou)}` : `${fmtNum(up.miou)} mIoU`} once today’s radar corrects them. Our own map reaches ${fmtNum(own.miou)} after the multi‑date fill${isNum(open?.miou) ? ` and ${fmtNum(open.miou)} with the gap left open` : ''}. Part of that lead is the product agreeing with itself.`,
    }
  const ci = mapRows(md, level, classifier).find((r) => r.id === MULTIDATE)?.diff?.ci
  return {
    id: 'landcover',
    title: isNum(ci?.[0]) && ci[0] > 0 ? 'The land-cover map needs the other dates' : 'The land-cover map does not clearly improve',
    text: `${text} After a network’s fill the map does not clearly improve.`,
  }
}

/** How well the map agrees after the multi-date fill, on the true image and with the gap left open, then under real clouds
 *  (`real`: unless that is said elsewhere). */
function mapSentence(md: Multidate | null | undefined, level: string, classifier: string, real = true): string | null {
  const rows = mapRows(md, level, classifier)
  const at = (id: string) => rows.find((r) => r.id === id)?.miou
  const [fill, none, truth] = [at(MULTIDATE), at('nofill'), at('true')]
  if (!isNum(fill) || !isNum(none)) return null
  return `After the multi‑date fill it agrees with Dynamic World at ${fmtNum(fill)} mIoU, with the gap left open at ${fmtNum(none)}${isNum(truth) ? `, on the true image at ${fmtNum(truth)}` : ''}.${real ? realMap(md, classifier) : ''}`
}

/** Agreement of the map under real clouds after the multi-date fill and with the gap left open, and on how many sites it
 *  leads where the study's rule does not call that lead real. Then the same at the training sites scored later, read by classifiers
 *  of the same recipe without the region. */
function realMap(md: Multidate | null | undefined, classifier: string): string {
  const [fill, open] = [md?.real?.miou?.[MULTIDATE]?.[classifier], md?.real?.miou?.nofill?.[classifier]]
  if (!isNum(fill) || !isNum(open)) return ''
  const claim = md?.claims?.[`map_real_${classifier.split('_')[0]}`]
  const but = claim && claim.verdict !== 'real' && claim.sites_ahead < claim.n_sites ? `, but it leads on only ${claim.sites_ahead} of ${claim.n_sites} sites` : ''
  const more = ours(md)?.[classifier.startsWith('c06') ? 'map' : 'map_study']
  const pair = more && isNum(more.a) && isNum(more.b) ? `${fmtNum(more.a)} against ${fmtNum(more.b)}` : null
  const also = !more || !pair ? '' : mapGains(more) ? `, and at ${more.n_sites} more sites ${pair}` : `. At ${more.n_sites} more sites the lead does not hold (${pair})`
  return ` Under real clouds it is ${fmtNum(fill)} against ${fmtNum(open)}${but}${also}.`
}

/** Agreement of the land-cover map after each way of handling the gap, for one classifier (mean over its runs). */
export function mapRows(md: Multidate | null | undefined, level: string, classifier: string): { id: string; miou: number; diff: { value: number | null; ci: [number, number] | null } | null }[] {
  const rows = md?.landcover?.[level]?.[classifier] ?? []
  return ['true', 'regression', 'nofill', 'gaussian'].flatMap((id) => {
    const r = rows.find((x) => x.id === id)
    return r && isNum(r.miou) ? [{ id, miou: r.miou, diff: r.minus_nofill }] : []
  })
}

/** The map after the multi-date fill against the map with the gap left open, drawn clouds then real ones. */
export function multidateMap(md: Multidate | null | undefined, level: string, levelName: string, classifier: string): string | null {
  const rows = mapRows(md, level, classifier)
  const fill = rows.find((r) => r.id === MULTIDATE)
  const none = rows.find((r) => r.id === 'nofill')
  if (!fill || !none) return null
  const sure = isNum(fill.diff?.ci?.[0]) && fill.diff.ci[0] > 0
  const up = fill.miou > none.miou
  const drawn = `At ${levelName} the map made after the multi‑date fill ${up ? (sure ? 'agrees better' : 'leads, though not clearly,') : 'agrees no better'} with Dynamic World than one that leaves the gap: ${fmtNum(fill.miou)} against ${fmtNum(none.miou)} mIoU.`
  return drawn + realMap(md, classifier)
}
