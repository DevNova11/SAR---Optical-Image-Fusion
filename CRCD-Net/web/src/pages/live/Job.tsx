// An Earth Engine job of the Any area page: a pull of dates, or a search for real clouds. Progress, then the result.
import { Spinner } from '../../components/ui'
import type { LiveJob } from '../../lib/api'
import { fmtDate, prettyAoi } from '../../lib/format'
import type { Navigate } from '../../lib/router'

export const running = (j: LiveJob | null) => !!j && (j.state === 'queued' || j.state === 'running')
export const isSearch = (j: LiveJob | null) => j?.kind === 'realclouds'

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

/** Real cloudy dates of an area: each opens in the Explorer, filled and checked against its clear date. */
export function RealDates({ aoi, dates, navigate }: { aoi: string; dates: string[]; navigate: Navigate }) {
  return (
    <div className="open-in" role="group" aria-label={`Real cloudy dates over ${prettyAoi(aoi)}, open in the Explorer`}>
      {dates.map((t) => (
        <button key={t} type="button" className="btn small" onClick={() => navigate('explorer', { aoi, cloud: 'real', t })}>
          {fmtDate(t)}
        </button>
      ))}
    </div>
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
      {job.state === 'done' && search && job.result && (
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
