// For a pulled area: search a window for dates when real cloud covered part of it, with the study's own tool.
import { useState } from 'react'
import { Segmented } from '../../components/ui'
import type { LiveJob, LiveLimits, LiveRealRequest, RealPair } from '../../lib/api'
import { prettyAoi } from '../../lib/format'
import { defaultRealWindow, realWindowProblem } from '../../lib/live'
import type { Navigate } from '../../lib/router'
import { isSearch, Job, RealDates } from './Job'

export const steps = (min: number, max: number) => Array.from({ length: max - min + 1 }, (_, i) => ({ value: String(min + i), label: String(min + i) }))

export function RealClouds({
  aoi,
  lim,
  busy,
  job,
  found,
  onStart,
  navigate,
}: {
  aoi: string
  lim: LiveLimits
  busy: boolean
  job: LiveJob | null
  found: RealPair[]
  onStart: (req: LiveRealRequest) => void
  navigate: Navigate
}) {
  const [start, setStart] = useState(() => defaultRealWindow(lim).start)
  const [end, setEnd] = useState(() => defaultRealWindow(lim).end)
  const pairs = lim.real?.pairs ?? { min: 1, max: 4, default: 2 }
  const [n, setN] = useState(pairs.default)
  const issue = realWindowProblem(start, end, lim)
  return (
    <section className="live-real" aria-labelledby="live-real-title">
      <h3 id="live-real-title">Real clouds over {prettyAoi(aoi)}</h3>
      {found.length > 0 && (
        <>
          <p>Fill one of these cloudy dates in the Explorer:</p>
          <RealDates aoi={aoi} dates={found.map((p) => p.t)} navigate={navigate} />
        </>
      )}
      <p className="field-hint">
        A search looks for dates with 20 to 80% of the box under cloud or shadow, a clear image within 15 days to check the fill against, and
        radar nearby. The study’s 24 real scenes were picked the same way.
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
      {isSearch(job) && job!.aoi === aoi && <Job job={job!} navigate={navigate} />}
    </section>
  )
}
