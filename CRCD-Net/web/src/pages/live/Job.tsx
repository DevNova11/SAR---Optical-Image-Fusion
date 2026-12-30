// An Earth Engine job of the Any area page: a pull of dates, a search for real clouds, or the newest cloudy image.
// Progress, then the result.
import { Spinner } from '../../components/ui'
import type { LiveJob, RealPair } from '../../lib/api'
import { fmtDate, prettyAoi } from '../../lib/format'
import type { Navigate } from '../../lib/router'
import { NearImages } from '../explorer/Setup'

export const running = (j: LiveJob | null) => !!j && (j.state === 'queued' || j.state === 'running')
export const isSearch = (j: LiveJob | null) => j?.kind === 'realclouds' || j?.kind === 'newest'

/** The pages a pulled area opens in; two of them compare dates. */
export function OpenIn({ aoi, dates, navigate, primary }: { aoi: string; dates: number; navigate: Navigate; primary?: boolean }) {
  const two = dates >= 2
  const why = two ? undefined : 'Needs two dates'
  return (
    <div className="open-in" role="group" aria-label={`Open ${prettyAoi(aoi)} in`}>
      <button type="button" className={`btn small${primary ? ' primary' : ''}`} onClick={() => navigate('explorer', { aoi })}>
        Explorer
      </button>
      <button type="button" className="btn small" disabled={!two} title={why} onClick={() => navigate('change', { aoi })}>
        Change
      </button>
      <button type="button" className="btn small" disabled={!two} title={why} onClick={() => navigate('provenance', { aoi })}>
        Provenance
      </button>
    </div>
  )
}

/** Real cloudy dates of an area: each opens in the Explorer, filled and, where a clear image is kept back for it, checked. */
export function RealDates({ aoi, pairs, navigate }: { aoi: string; pairs: Pick<RealPair, 't' | 't_ref'>[]; navigate: Navigate }) {
  return (
    <div className="open-in" role="group" aria-label={`Real cloudy dates over ${prettyAoi(aoi)}, open in the Explorer`}>
      {pairs.map((p) => (
        <button key={p.t} type="button" className="btn small" onClick={() => navigate('explorer', { aoi, cloud: 'real', t: p.t })}>
          {fmtDate(p.t)}
          {!p.t_ref && ', not scored'}
        </button>
      ))}
    </div>
  )
}

/** What the search for the newest cloudy image came back with: that date, the images of the same days, and why each newer
 *  image was left. */
function Newest({ job, navigate }: { job: LiveJob; navigate: Navigate }) {
  const t = job.result?.pairs[0]
  const near = job.result?.near ?? []
  const left = job.result?.passed_over ?? []
  if (!t) return null
  return (
    <>
      <p role="status">
        <b>{fmtDate(t)}</b> is the newest image with a cloud to fill.
        {near.length > 0 && (
          <>
            {' '}
            To help with it came <NearImages near={near} of={t} />.
          </>
        )}
      </p>
      <div className="open-in">
        <button type="button" className="btn small primary" onClick={() => navigate('explorer', { aoi: job.aoi, cloud: 'real', t })}>
          Fill it in the Explorer
        </button>
      </div>
      {left.length > 0 && (
        <ul className="job-skipped" aria-label="Newer images that were left out">
          {left.slice(0, 5).map((x) => (
            <li key={x.t}>
              <b>{fmtDate(x.t)}</b> left out: {x.why}
            </li>
          ))}
          {left.length > 5 && <li>and {left.length - 5} more between them</li>}
        </ul>
      )}
    </>
  )
}

export function Job({ job, navigate }: { job: LiveJob; navigate: Navigate }) {
  const search = isSearch(job)
  const pct = job.total ? Math.round((job.done / job.total) * 100) : 0
  const skipped = search ? [] : Object.entries(job.failed)
  const step = job.log[job.log.length - 1]?.replace(/^\d\d:\d\d:\d\d /, '') ?? 'Starting'
  const time = job.seconds !== null && <span className="num"> {Math.round(job.seconds)} s</span>
  return (
    <section className="job" aria-label={search ? 'Search for real clouds' : 'Pull from Earth Engine'}>
      {running(job) && (
        <>
          <p className="job-head">
            <b>{search ? 'Searching' : `${job.done} of ${job.total} dates`}</b>
            {time}
          </p>
          {!search && (
            <div className="progress" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct} aria-label="Dates pulled">
              <i style={{ width: `${pct}%` }} />
            </div>
          )}
          <Spinner label={step} />
        </>
      )}
      {job.state === 'done' && !search && (
        <>
          <p role="status">
            <b>{prettyAoi(job.aoi)} is ready</b>, with {job.ok.length} of {job.total} dates. Open it in:
          </p>
          <OpenIn aoi={job.aoi} dates={job.ok.length} navigate={navigate} primary />
        </>
      )}
      {job.state === 'done' && job.kind === 'newest' && <Newest job={job} navigate={navigate} />}
      {job.state === 'done' && job.kind === 'realclouds' && job.result && (
        <p role="status">
          Found {job.result.pairs.length} cloudy {job.result.pairs.length === 1 ? 'date' : 'dates'} with a clear one nearby.
        </p>
      )}
      {job.state === 'failed' && (
        <p className="bad-text" role="alert">
          {job.error ?? (search ? 'The search failed.' : 'The pull failed.')}
        </p>
      )}
      {skipped.length > 0 && (
        <ul className="job-skipped">
          {skipped.map(([d, why]) => (
            <li key={d}>
              <b>{fmtDate(d)}</b> skipped: {why}
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
