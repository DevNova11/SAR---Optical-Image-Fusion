import { Fragment, useEffect, useState, type ReactNode } from 'react'
import { Check } from 'lucide-react'
import { Disclosure, idBreaks } from '../../components/ui'
import type { Aoi, CkptOption, CompareResult, MethodId, Multidate, NearImage, RealPair } from '../../lib/api'
import { classifierDefaultNote, fusionDefaultNote } from '../../lib/checkpoints'
import { useData } from '../../lib/data'
import { daysBetween, fmtDate, fmtGap, fmtNum, fmtPct, prettyAoi } from '../../lib/format'
import { expectWorth } from '../../lib/multidate'
import type { Navigate } from '../../lib/router'
import { shortMethod, unscored } from '../../lib/takeaway'

/** The closest fill first, then the study's network and the plain fill both are measured against; last the two ways to a
 *  map without a fill. */
export const METHOD_ORDER: MethodId[] = ['multidate', 'fusion', 'baseline', 'cloud_aware', 'updated']
const METHOD_NOTE: Record<MethodId, string> = {
  multidate: 'Other clear dates of this place, fitted to this image.',
  fusion: 'Our network, from radar and visible ground.',
  baseline: 'Nearby visible pixels are spread into it. No radar.',
  cloud_aware: 'The gap stays. Land cover under it is read from radar.',
  updated: 'Dynamic World’s maps of other dates, corrected by radar. No image.',
}

const most = (xs: (number | null | undefined)[]) => {
  const v = xs.filter((x): x is number => typeof x === 'number' && Number.isFinite(x))
  return v.length > 1 ? Math.max(...v) : null
}

/** Why a real cloud cannot be chosen here, and where there is one. */
export function NoRealClouds({ aoi, sites, failed, navigate }: { aoi: Pick<Aoi, 'aoi' | 'split'>; sites: string[]; failed: boolean; navigate: Navigate }) {
  if (failed) return <span className="field-hint">The list of real cloudy scenes did not load. Reload the page to try again.</span>
  if (aoi.split === 'live')
    return (
      <span className="field-hint">
        No real cloudy date is saved for this area.{' '}
        <button type="button" className="link" onClick={() => navigate('live', { aoi: aoi.aoi })}>
          Search for one
        </button>
      </span>
    )
  const near = sites.find((s) => !s.startsWith('custom_')) ?? sites[0] // rather a site with a name than one with coordinates
  if (!near) return <span className="field-hint">There are no real cloudy scenes on this computer.</span>
  return (
    <span className="field-hint">
      Real cloudy scenes exist for {sites.length} validation sites, not this one.{' '}
      <button type="button" className="link" onClick={() => navigate('explorer', { aoi: near, cloud: 'real' })}>
        Open {prettyAoi(near)}
      </button>
    </span>
  )
}

/** What a method did in this run, where that is worth knowing: which dates it was built from, and the score it expected
 *  where there is a measured one to set beside it. */
export function methodNote(id: MethodId, result: CompareResult | null): string {
  const r = result?.methods.find((m) => m.method === id)
  const [refs, near] = [r?.refs ?? [], r?.near ?? []]
  if (r?.status === 'unavailable' && r.message) return `Not run: ${r.message}.`
  if (r?.status !== 'ok' || !(refs.length || near.length)) return METHOD_NOTE[id]
  if (id === 'updated') return `Dynamic World’s maps of ${listDates(refs)}, corrected by radar.`
  if (near.length) {
    const shows = `which ${near.length > 1 ? 'show' : 'shows'} ${fmtPct(result?.real?.near_shown)} of the gap`
    return `From ${listDates(near)}, ${shows}${refs.length ? `, and from ${listDates(refs)}` : ''}. All fitted to this image.`
  }
  return `From ${listDates(refs)}, fitted to this image.${r.expected && !unscored(result) ? ` It expected ${fmtNum(r.expected.psnr, 1)} dB.` : ''}`
}

/** '1 Feb 2018, 2020 and 2022' when only the year differs, else the full dates. Oldest first. */
export function listDates(dates: string[]): string {
  const ds = [...dates].sort()
  const sameDay = ds.every((d) => d.slice(5) === ds[0].slice(5))
  const names = ds.map((d, i) => (sameDay && i ? d.slice(0, 4) : fmtDate(d)))
  return names.length < 2 ? names.join('') : `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`
}

/** The methods to run and, once they have run, their scores: one table to choose from and to read. */
export function Methods({
  chosen,
  onToggle,
  colors,
  result,
}: {
  chosen: MethodId[]
  onToggle: (id: MethodId) => void
  colors: Record<string, string>
  result: CompareResult | null
}) {
  const ran = (id: MethodId) => result?.methods.find((m) => m.method === id && m.status === 'ok')
  const of = (id: MethodId) => ran(id)?.scores
  const blind = unscored(result) // a cloud nobody has seen under: one estimate instead of two scores
  const bestP = most(METHOD_ORDER.map((id) => of(id)?.psnr_hidden))
  const bestM = most(METHOD_ORDER.map((id) => of(id)?.miou_hidden))
  const cell = (v: number | null | undefined, best: number | null, digits: number, none: string) =>
    v === null || v === undefined ? <span className="none">{none}</span> : v === best ? <b>{fmtNum(v, digits)}</b> : fmtNum(v, digits)
  return (
    <div className="field">
      <table className="methods">
        <thead>
          <tr>
            <th scope="col">Ways to handle the gap</th>
            {blind ? (
              <th scope="col" colSpan={2}>
                Expected PSNR, dB
              </th>
            ) : (
              <>
                <th scope="col">{result && 'PSNR, dB'}</th>
                <th scope="col">{result && 'mIoU'}</th>
              </>
            )}
          </tr>
        </thead>
        {METHOD_ORDER.map((id) => {
          const s = of(id)
          const on = chosen.includes(id)
          const said = ran(id)?.expected
          const none = id === 'updated' ? 'no image' : id === 'cloud_aware' ? 'no fill' : '—'
          return (
            <tbody key={id} className={on ? undefined : 'off'}>
              <tr>
                <th scope="row">
                  <button type="button" className="method" aria-pressed={on} aria-describedby={`method-${id}`} onClick={() => onToggle(id)}>
                    <span className="check" aria-hidden>
                      {on && <Check size={13} strokeWidth={3.2} />}
                    </span>
                    <b>
                      <i className="swatch round" style={{ background: colors[id] }} aria-hidden />
                      {shortMethod(id)}
                    </b>
                  </button>
                </th>
                {blind ? (
                  <td colSpan={2}>{said ? <b>{`${fmtNum(said.psnr, 1)} ± ${fmtNum(said.margin, 1)}`}</b> : s && <span className="none">{none === '—' ? 'no estimate' : none}</span>}</td>
                ) : (
                  <>
                    <td>{result && s && cell(s.psnr_hidden, bestP, 2, none)}</td>
                    <td>{result && s && cell(s.miou_hidden, bestM, 3, '—')}</td>
                  </>
                )}
              </tr>
              {/* a row of its own, so that it runs on under the scores; a click on it is a click on the box above */}
              <tr className="method-note" onClick={() => onToggle(id)}>
                <td colSpan={3} id={`method-${id}`}>
                  {methodNote(id, result)}
                </td>
              </tr>
            </tbody>
          )
        })}
      </table>
      {!chosen.length && <span className="field-hint bad">Choose at least one method.</span>}
    </div>
  )
}

/** What the numbers in the table are, said once, after the first run. The updated map is checked against the product it
 *  was made from, which has to be said wherever its score stands beside the others. */
export function ScoreNote({ result, md }: { result: CompareResult; md?: Multidate | null }) {
  const updated = result.methods.some((m) => m.method === 'updated' && m.status === 'ok')
  if (unscored(result))
    return result.methods.some((m) => m.expected) ? (
      <p className="field-hint">
        <b>Expected PSNR</b> is how close the multi‑date fill thinks it comes, told from how well it matches the ground that is still visible.
        Higher is better. {expectWorth(md, result.methods.some((m) => !!m.near?.length))}
      </p>
    ) : null
  return (
    <p className="field-hint">
      <b>PSNR</b> is how close the fill comes to {result.mode === 'real' ? 'the clear image' : 'the true image'}. <b>mIoU</b>, from 0 to 1, is how well the
      land‑cover map agrees with Dynamic World, which is not ground truth. Both count hidden pixels only, and higher is better.
      {updated && ' The updated map starts from Dynamic World itself, so part of its mIoU is that product agreeing with its own maps of other dates.'}
    </p>
  )
}

/** The images taken a few days from a cloudy one, each with what is known of it: 'clear' or its share under cloud. */
export function NearImages({ near, of }: { near: NearImage[]; of: string }) {
  return near.map((n, i) => (
    <Fragment key={n.t}>
      {i > 0 && (i === near.length - 1 ? ' and ' : ', ')}
      <b>{fmtDate(n.t)}</b> ({n.hide <= 0.02 ? 'clear' : `${fmtPct(n.hide)} under cloud`}, {fmtGap(daysBetween(of, n.t))})
    </Fragment>
  ))
}

/** What the chosen real cloud hides, and which clear image it is checked against, or which images help to fill it. */
export function RealPairFacts({ pair }: { pair: RealPair }) {
  const lags = (pair.radar ?? []).map((d) => daysBetween(pair.t, d)).sort((a, b) => Math.abs(a) - Math.abs(b))
  const old = Math.abs(lags[0] ?? 0) > 6 // the radar passes over some places only every 12 to 24 days
  return (
    <p className="field-hint">
      <b>{fmtPct(pair.hide)} of the scene is hidden:</b> cloud {fmtPct(pair.cloud)}, shadow {fmtPct(pair.shadow)}, and a margin around
      them.{' '}
      {pair.t_ref ? (
        <>
          The fills are checked against <b>{fmtDate(pair.t_ref)}</b>, a clear image {fmtGap(pair.gap_days)}. Whatever changed in between counts
          against every method, so compare them with each other.
          {pair.labels === false && ' That date has no Dynamic World labels, so land cover is not scored.'}
        </>
      ) : (
        <>
          {!!pair.near?.length && (
            <>
              The multi‑date fill is also given <NearImages near={pair.near} of={pair.t} />.{' '}
            </>
          )}
          {old && <>The nearest radar image was taken {fmtGap(lags[0])}. </>}
          No image is kept back to check the fills against, so they are not scored. The multi‑date fill says how close it expects to be.
        </>
      )}
    </p>
  )
}

/** Options in their discovery order, grouped by the API's plain group name (first appearance decides the order). */
function groupCheckpoints(options: CkptOption[]): [string, CkptOption[]][] {
  const out = new Map<string, CkptOption[]>()
  for (const o of options) {
    const g = o.group ?? 'Checkpoints'
    if (!out.has(g)) out.set(g, [])
    out.get(g)!.push(o)
  }
  return [...out.entries()]
}

export interface Choice {
  fusion: string
  classifier: string
}

/** Which trained weights: useful to repeat a result, not needed for a first run. */
export function MoreSettings({ ckpt, setCkpt }: { ckpt: Choice; setCkpt: (c: Choice) => void }) {
  const { meta } = useData()
  const m = meta.data
  if (!m) return null
  return (
    <Disclosure bare summary="Model weights">
      <div className="stack gap-16">
        {(['fusion', 'classifier'] as const).map((k) => {
          const g = m.checkpoints[k]
          const def = g.options.find((o) => o.path === g.default)
          const path = ckpt[k] === 'default' ? g.default : ckpt[k]
          return (
            <label key={k} className="field">
              <span className="field-label">{k === 'fusion' ? 'Fill model' : 'Land-cover classifier'}</span>
              <select className="select" value={ckpt[k]} onChange={(e) => setCkpt({ ...ckpt, [k]: e.target.value })}>
                <option value="default">Default: {def?.label ?? g.default?.split('/').pop() ?? 'none found'}</option>
                {groupCheckpoints(g.options).map(([group, opts]) => (
                  <optgroup key={group} label={group}>
                    {opts.map((o) => (
                      <option key={o.path} value={o.path} title={o.path}>
                        {o.label ?? o.path} {o.status !== 'found' ? `(${o.status})` : ''}
                      </option>
                    ))}
                  </optgroup>
                ))}
              </select>
              {path && <span className="id fine muted">{idBreaks(path)}</span>}
            </label>
          )
        })}
        <p className="field-hint">
          {fusionDefaultNote(m.checkpoints.fusion)} {classifierDefaultNote(m.checkpoints.classifier)}
        </p>
      </div>
    </Disclosure>
  )
}

/** Seconds since `from`, counted in its own small part of the page. */
export function Elapsed({ from, children }: { from: number; children?: (s: number) => ReactNode }) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const t = setInterval(() => setNow(Date.now()), 500)
    return () => clearInterval(t)
  }, [])
  const s = Math.max(0, Math.round((now - from) / 1000))
  return <>{children ? children(s) : `${s} s`}</>
}
