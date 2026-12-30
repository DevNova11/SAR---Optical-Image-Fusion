// For a pulled area: fetch the newest cloudy image, or search a window for cloudy dates that can be checked, both with the
// study's own tool.
import { useState } from 'react'
import { Segmented } from '../../components/ui'
import type { LiveJob, LiveLimits, LiveRealRequest, RealPair } from '../../lib/api'
import { fmtNum, fmtPct, isNum, prettyAoi } from '../../lib/format'
import { useData } from '../../lib/data'
import { defaultRealWindow, realWindowProblem } from '../../lib/live'
import type { Navigate } from '../../lib/router'
import { Job, RealDates } from './Job'

export const steps = (min: number, max: number) => Array.from({ length: max - min + 1 }, (_, i) => ({ value: String(min + i), label: String(min + i) }))

export function RealClouds({
  aoi,
  lim,
  busy,
  job,
  found,
  onStart,
  onNewest,
  navigate,
}: {
  aoi: string
  lim: LiveLimits
  busy: boolean
  job: LiveJob | null
  found: RealPair[]
  onStart: (req: LiveRealRequest) => void
  onNewest: () => void
  navigate: Navigate
}) {
  const [start, setStart] = useState(() => defaultRealWindow(lim).start)
  const [end, setEnd] = useState(() => defaultRealWindow(lim).end)
  const pairs = lim.real?.pairs ?? { min: 1, max: 4, default: 2 }
  const [n, setN] = useState(pairs.default)
  const issue = realWindowProblem(start, end, lim)
  const mine = job?.aoi === aoi ? job : null
  const closer = useData().results.data?.multidate?.near?.headline_25?.gain_shown.value
  return (
    <section className="live-real" aria-labelledby="live-real-title">
      <h3 id="live-real-title">Real clouds over {prettyAoi(aoi)}</h3>
      {found.length > 0 && (
        <>
          <p>Fill one of these cloudy dates in the Explorer:</p>
          <RealDates aoi={aoi} pairs={found} navigate={navigate} />
        </>
      )}
      {lim.newest && (
        <div className="live-way">
          <h4>The newest cloudy image</h4>
          <p className="field-hint">
            The latest image of the last {lim.newest.days} days with {Math.round(lim.newest.cover[0] * 100)} to {fmtPct(lim.newest.cover[1])} of
            the box under cloud or shadow. The images of the {lim.newest.near_days ?? 10} days before and after it come along and go into the
            multi‑date fill{isNum(closer) && `, which they brought about ${fmtNum(closer, 0)} dB closer on validation scenes wherever they showed the ground`}.
            Nothing is kept back to check the fill against, but it says how close it expects to be.
          </p>
          <div className="bench-run">
            <button type="button" className="btn" disabled={busy} onClick={onNewest}>
              Get the newest one
            </button>
            <p>Takes one to three minutes.</p>
          </div>
          {mine?.kind === 'newest' && <Job job={mine} navigate={navigate} />}
        </div>
      )}
      <h4>Cloudy dates to test the fills on</h4>
      <p className="field-hint">
        Dates with 20 to 80% of the box under cloud or shadow, radar nearby, and a clear image within 15 days. That one is kept back, and each
        fill is scored against it. The study’s 24 real scenes were picked the same way.
      </p>
      <div className="field-pair">
        <label className="field">
          <span className="field-label">Search from</span>
          <input className="input num" type="date" min={lim.earliest} max={lim.latest} value={start} aria-invalid={!!issue} onChange={(e) => setStart(e.target.value)} />
        </label>
        <label className="field">
          <span className="field-label">To</span>
          <input className="input num" type="date" min={lim.earliest} max={lim.latest} value={end} aria-invalid={!!issue} onChange={(e) => setEnd(e.target.value)} />
        </label>
      </div>
      <div className="live-many">
        <span className="field-label" aria-hidden>
          Dates to find, at most
        </span>
        <Segmented label="Cloudy dates to find, at most" size="small" value={String(n)} onChange={(v) => setN(Number(v))} options={steps(pairs.min, pairs.max)} />
      </div>
      {issue && (
        <p className="bad-text" role="status">
          {issue}
        </p>
      )}
      <div className="bench-run">
        <button type="button" className="btn" disabled={busy || !!issue} onClick={() => onStart({ aoi, start, end, max_pairs: n })}>
          Find cloudy dates
        </button>
        <p>About 10 s for each year searched, then a minute for each date found.</p>
      </div>
      {mine?.kind === 'realclouds' && <Job job={mine} navigate={navigate} />}
    </section>
  )
}
