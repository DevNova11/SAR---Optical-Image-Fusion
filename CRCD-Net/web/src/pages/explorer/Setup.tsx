import { useEffect, useState, type ReactNode } from 'react'
import { Check } from 'lucide-react'
import { Disclosure, Stepper } from '../../components/ui'
import type { Aoi, CkptOption, CompareResult, MethodId, RealPair } from '../../lib/api'
import { fusionDefaultNote } from '../../lib/checkpoints'
import { useData } from '../../lib/data'
import { fmtDate, fmtGap, fmtNum, fmtPct, prettyAoi } from '../../lib/format'
import type { Navigate } from '../../lib/router'
import { shortMethod } from '../../lib/takeaway'

/** The model first, then the plain fill it is measured against, then the way around filling. */
export const METHOD_ORDER: MethodId[] = ['fusion', 'baseline', 'cloud_aware']
const METHOD_NOTE: Record<MethodId, string> = {
  fusion: 'Our trained network uses radar and the visible ground.',
  baseline: 'Nearby visible pixels are spread into it. No radar.',
  cloud_aware: 'The gap stays. Land cover under it is read from radar.',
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
  const of = (id: MethodId) => result?.methods.find((m) => m.method === id && m.status === 'ok')?.scores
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
            <th scope="col">{result && 'PSNR, dB'}</th>
            <th scope="col">{result && 'mIoU'}</th>
          </tr>
        </thead>
        {METHOD_ORDER.map((id) => {
          const s = of(id)
          const on = chosen.includes(id)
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
                <td>{result && s && cell(s.psnr_hidden, bestP, 2, 'no fill')}</td>
                <td>{result && s && cell(s.miou_hidden, bestM, 3, '—')}</td>
              </tr>
              {/* a row of its own, so that it runs on under the scores; a click on it is a click on the box above */}
              <tr className="method-note" onClick={() => onToggle(id)}>
                <td colSpan={3} id={`method-${id}`}>
                  {METHOD_NOTE[id]}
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

/** What the two scores in the table are, said once, after the first run. */
export function ScoreNote({ real }: { real: boolean }) {
  return (
    <p className="field-hint">
      <b>PSNR</b> is how close the fill comes to {real ? 'the clear image' : 'the true image'}. <b>mIoU</b>, from 0 to 1, is how well the
      land‑cover map agrees with Dynamic World, which is not ground truth. Both count hidden pixels only, and higher is better.
    </p>
  )
}

/** What the chosen real cloud hides, and which clear image it is checked against. */
export function RealPairFacts({ pair }: { pair: RealPair }) {
  return (
    <p className="field-hint">
      <b>{fmtPct(pair.hide)} of the scene is hidden:</b> cloud {fmtPct(pair.cloud)}, shadow {fmtPct(pair.shadow)}, and a margin around
      them. The fills are checked against {pair.t_ref ? <b>{fmtDate(pair.t_ref)}</b> : 'an unknown date'}, a clear image{' '}
      {fmtGap(pair.gap_days)}. Whatever changed in between counts against every method, so compare them with each other.
      {pair.labels === false && ' That date has no Dynamic World labels, so land cover is not scored.'}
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

/** Which cloud shape and which trained weights: useful to repeat a result, not needed for a first run. */
export function MoreSettings({
  seed,
  setSeed,
  ckpt,
  setCkpt,
}: {
  /** null: a real cloud has no shape to choose */
  seed: number | null
  setSeed: (v: number) => void
  ckpt: Choice
  setCkpt: (c: Choice) => void
}) {
  const { meta } = useData()
  const m = meta.data
  if (!m) return null
  return (
    <Disclosure bare summary={seed === null ? 'Model weights' : 'Cloud shape and model weights'}>
      <div className="stack gap-16">
        {seed !== null && <Stepper label="Cloud shape" value={seed} min={0} max={m.seed_max} onChange={setSeed} />}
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
              {path && <span className="id fine muted">{path}</span>}
            </label>
          )
        })}
        <p className="field-hint">{fusionDefaultNote(m.checkpoints.fusion)}</p>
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
