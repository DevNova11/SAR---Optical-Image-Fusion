import { CloudDownload, Hand, LocateFixed, SquareDashedMousePointer } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import { Callout, Segmented, Spinner } from '../components/ui'
import { api, type Aoi, type BBox, type LiveJob } from '../lib/api'
import { useData } from '../lib/data'
import { fmtDate, fmtLat, fmtLon, liveBox, prettyAoi } from '../lib/format'
import { boxAround, boxProblem, datesProblem, defaultDates, liveNameOf, sideKm, spreadDates } from '../lib/live'
import type { Navigate } from '../lib/router'
import { GlobeMap } from '../map/GlobeMap'

const SIZES = [1, 2, 3, 5] as const
const STATIC_DISCLAIMER =
  'Live area: pulled from Earth Engine on request, outside the study (no split, never trained on or scored in the evaluation). ' +
  'Scores here are agreement with Dynamic World weak labels on synthetic clouds, an illustration only, not evidence.'

const running = (j: LiveJob | null) => !!j && (j.state === 'queued' || j.state === 'running')

function boxOf(a: Aoi): BBox | null {
  const b = liveBox(a.aoi)
  return b ? [b.w, b.s, b.e, b.n] : null
}

/** The three workspaces a pulled area opens in; change and provenance need two dates. */
function OpenIn({ aoi, dates, navigate }: { aoi: string; dates: number; navigate: Navigate }) {
  return (
    <div className="row gap-8 wrap">
      <button className="btn primary small" onClick={() => navigate('explorer', { aoi })}>
        Explore
      </button>
      <button className="btn small" disabled={dates < 2} onClick={() => navigate('change', { aoi })}>
        Change
      </button>
      <button className="btn small" disabled={dates < 2} onClick={() => navigate('provenance', { aoi })}>
        Provenance
      </button>
    </div>
  )
}

function JobPanel({ job, navigate }: { job: LiveJob; navigate: Navigate }) {
  const pct = job.total ? Math.round((job.done / job.total) * 100) : 0
  const failed = Object.entries(job.failed)
  return (
    <div className="live-job stack gap-12" aria-live="polite">
      <div className="row gap-12 wrap" style={{ justifyContent: 'space-between' }}>
        <b>{prettyAoi(job.aoi)}</b>
        <span className="small muted num">
          {job.done} of {job.total} dates{job.seconds !== null ? ` · ${Math.round(job.seconds)} s` : ''}
        </span>
      </div>
      <div className="live-progress" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct} aria-label="Download progress">
        <i style={{ width: `${pct}%` }} />
      </div>
      {running(job) && <Spinner label={job.log[job.log.length - 1]?.replace(/^\d\d:\d\d:\d\d /, '') ?? 'Starting the Earth Engine pull…'} />}
      {job.state === 'done' && (
        <>
          <p className="small">
            Ready: {job.ok.length} of {job.total} dates ({job.ok.map((d) => fmtDate(d)).join(', ')}).
          </p>
          <OpenIn aoi={job.aoi} dates={job.ok.length} navigate={navigate} />
        </>
      )}
      {job.state === 'failed' && <p className="small error-text">{job.error ?? 'The pull failed.'}</p>}
      {failed.length > 0 && (
        <ul className="live-failed small">
          {failed.map(([d, why]) => (
            <li key={d}>
              <b>{fmtDate(d)}</b> skipped: {why}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

export function LiveArea({ navigate }: { navigate: Navigate }) {
  const { meta, aois } = useData()
  const lim = meta.data?.live
  const list = useMemo(() => aois.data?.aois ?? [], [aois.data])
  const mine = useMemo(() => list.filter((a) => a.split === 'live').sort((a, b) => a.aoi.localeCompare(b.aoi)), [list])

  const [mode, setMode] = useState<'move' | 'draw'>('move')
  const [box, setBox] = useState<BBox | null>(null)
  const [focusBox, setFocusBox] = useState<BBox | null>(null)
  const [lat, setLat] = useState('')
  const [lon, setLon] = useState('')
  const [km, setKm] = useState<(typeof SIZES)[number]>(2)
  const [start, setStart] = useState('')
  const [end, setEnd] = useState('')
  const [n, setN] = useState(4)
  const [job, setJob] = useState<LiveJob | null>(null)
  const [sending, setSending] = useState(false)
  const [sendError, setSendError] = useState<string | null>(null)

  // the August defaults: five years ago to one year ago, four dates
  useEffect(() => {
    if (!lim || start) return
    const d = defaultDates(lim)
    setStart(d.start)
    setEnd(d.end)
    setN(lim.n_dates.default)
  }, [lim, start])

  // a reload keeps watching a pull that is still running
  useEffect(() => {
    const ac = new AbortController()
    api
      .liveJobs(ac.signal)
      .then((r) => {
        const j = r.jobs.find((x) => x.state === 'queued' || x.state === 'running')
        if (j) setJob(j)
      })
      .catch(() => {})
    return () => ac.abort()
  }, [])

  useEffect(() => {
    if (!job || !running(job)) return
    const t = window.setTimeout(async () => {
      try {
        const j = await api.liveJob(job.id)
        setJob(j)
        if (!running(j)) aois.reload() // the new area joins the site lists
      } catch (e) {
        setSendError(`Lost track of the pull: ${(e as Error).message}`)
        setJob({ ...job, state: 'failed', error: 'The API stopped answering; files it finished are kept.' })
      }
    }, 1500)
    return () => window.clearTimeout(t)
  }, [job, aois])

  const boxIssue = lim ? boxProblem(box, lim) : null
  const datesIssue = lim ? datesProblem(start, end, n, lim) : null
  const preview = spreadDates(start, end, n)
  const size = box ? sideKm(box) : null
  const existing = box ? list.find((a) => a.aoi === liveNameOf(box)) : undefined
  const canPull = !!lim && !!box && !boxIssue && !datesIssue && !sending && !running(job)

  const usePoint = () => {
    const la = Number(lat)
    const lo = Number(lon)
    if (!Number.isFinite(la) || !Number.isFinite(lo) || Math.abs(la) > 84 || Math.abs(lo) > 180 || lat.trim() === '' || lon.trim() === '') {
      setSendError('Enter a latitude (−56 to 84) and a longitude (−180 to 180) in decimal degrees.')
      return
    }
    setSendError(null)
    const b = boxAround(la, lo, km)
    setBox(b)
    setFocusBox(b)
  }

  const pull = async () => {
    if (!box || !lim) return
    setSending(true)
    setSendError(null)
    try {
      setJob(await api.liveStart({ bbox: box, start, end, n_dates: n }))
    } catch (e) {
      setSendError((e as Error).message)
    } finally {
      setSending(false)
    }
  }

  const show = (a: Aoi) => {
    const b = boxOf(a)
    if (!b) return
    setBox(b)
    setFocusBox(b)
  }

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1 className="page-title">Any area</h1>
          <p className="page-sub">
            Draw a box anywhere on Earth. The server pulls Sentinel‑2, Sentinel‑1 and Dynamic World for it from Google Earth Engine, with the same
            recipe as the study’s data, and the area then opens in Explorer, Change and Provenance.
          </p>
        </div>
      </div>

      <Callout tone="warn">
        <b>Outside the study.</b> {lim?.disclaimer ?? STATIC_DISCLAIMER}
      </Callout>

      <div className="live-grid">
        <section className="live-map" aria-label="Map for drawing the area">
          <GlobeMap
            aois={list}
            selected={existing?.aoi}
            onSelect={(a) => {
              const hit = list.find((x) => x.aoi === a)
              if (hit?.split === 'live') show(hit)
              else navigate('explorer', { aoi: a })
            }}
            fill={0.9}
            cooperative={false}
            drawing={mode === 'draw'}
            box={box}
            boxOk={!boxIssue}
            onBox={(b) => setBox(b)}
            focusBox={focusBox}
          />
          <div className="live-tools">
            <Segmented
              label="Map mode"
              size="small"
              value={mode}
              onChange={setMode}
              options={[
                { value: 'move', label: 'Move' },
                { value: 'draw', label: 'Draw a box' },
              ]}
            />
            <span className="live-tip">
              {mode === 'draw' ? (
                <>
                  <SquareDashedMousePointer size={14} aria-hidden /> Press and drag to draw. Scroll to zoom.
                </>
              ) : (
                <>
                  <Hand size={14} aria-hidden /> Drag to move, scroll to zoom in, then switch to Draw a box.
                </>
              )}
            </span>
          </div>
        </section>

        <aside className="live-side panel card stack gap-16" aria-label="Area and dates">
          <div className="stack gap-8">
            <span className="field-label">Area</span>
            {box ? (
              <dl className="kv live-kv">
                <dt>Size</dt>
                <dd className="num">
                  {size![0].toFixed(2)} × {size![1].toFixed(2)} km · {(size![0] * size![1]).toFixed(1)} km²
                </dd>
                <dt>Centre</dt>
                <dd className="num">
                  {fmtLat((box[1] + box[3]) / 2, 4)} {fmtLon((box[0] + box[2]) / 2, 4)}
                </dd>
              </dl>
            ) : (
              <p className="small muted">Draw a box on the map, or use a centre point below.</p>
            )}
            {box && boxIssue && <p className="small warn-text">{boxIssue}</p>}
            {lim && (
              <p className="xs faint">
                Each side {lim.min_side_km}–{lim.max_side_km} km, at most {lim.max_area_km2} km². The study’s sites are about 2 × 2 km.
              </p>
            )}
          </div>

          <fieldset className="live-point stack gap-8">
            <legend className="field-label">Or a centre point</legend>
            <div className="row gap-8">
              <input className="search grow num" inputMode="decimal" placeholder="Lat. e.g. 17.425" aria-label="Latitude" value={lat} onChange={(e) => setLat(e.target.value)} />
              <input className="search grow num" inputMode="decimal" placeholder="Lon. e.g. 78.478" aria-label="Longitude" value={lon} onChange={(e) => setLon(e.target.value)} />
            </div>
            <div className="row gap-8 wrap">
              <Segmented
                label="Box size"
                size="small"
                value={String(km) as `${(typeof SIZES)[number]}`}
                onChange={(v) => setKm(Number(v) as (typeof SIZES)[number])}
                options={SIZES.map((s) => ({ value: String(s) as `${(typeof SIZES)[number]}`, label: `${s} km` }))}
              />
              <button type="button" className="btn small" onClick={usePoint}>
                <LocateFixed size={15} aria-hidden /> Use this point
              </button>
            </div>
          </fieldset>

          <div className="stack gap-8">
            <span className="field-label">Dates</span>
            <div className="row gap-8">
              <label className="field grow">
                <span className="xs muted">From</span>
                <input className="search num" type="date" min={lim?.earliest} max={lim?.latest} value={start} onChange={(e) => setStart(e.target.value)} />
              </label>
              <label className="field grow">
                <span className="xs muted">To</span>
                <input className="search num" type="date" min={lim?.earliest} max={lim?.latest} value={end} onChange={(e) => setEnd(e.target.value)} />
              </label>
            </div>
            <div className="row gap-12" style={{ alignItems: 'center' }}>
              <span className="small muted">Dates to pull</span>
              <Segmented
                label="Number of dates"
                size="small"
                value={String(n)}
                onChange={(v) => setN(Number(v))}
                options={Array.from({ length: (lim?.n_dates.max ?? 6) - (lim?.n_dates.min ?? 2) + 1 }, (_, i) => {
                  const v = String((lim?.n_dates.min ?? 2) + i)
                  return { value: v, label: v }
                })}
              />
            </div>
            {datesIssue ? (
              <p className="small warn-text">{datesIssue}</p>
            ) : preview.length > 0 ? (
              <p className="xs muted">Pulls {preview.map((d) => fmtDate(d)).join(' · ')}. Each is a ±45‑day median around that day.</p>
            ) : null}
          </div>

          {existing && (
            <p className="small muted">
              This box was pulled before ({existing.dates.length} dates). Dates already downloaded are reused, not pulled again.
            </p>
          )}

          <button type="button" className="btn primary" disabled={!canPull} onClick={pull}>
            <CloudDownload size={17} aria-hidden /> {sending ? 'Starting…' : running(job) ? 'A pull is running…' : 'Pull from Earth Engine'}
          </button>
          <p className="xs faint">About 30 seconds per date. Cloud‑masked Sentinel‑2 and speckle‑filtered Sentinel‑1 medians, and the nearest Dynamic World scene, on the area’s UTM grid at 10 m.</p>
          {sendError && (
            <p className="small error-text" role="alert">
              {sendError}
            </p>
          )}
          {job && <JobPanel job={job} navigate={navigate} />}
        </aside>
      </div>

      <section className="section" aria-labelledby="mine-title">
        <h2 id="mine-title" className="fig-title" style={{ marginBottom: 'var(--s-4)' }}>
          Your areas {mine.length > 0 && <span className="faint">· {mine.length}</span>}
        </h2>
        {mine.length === 0 ? (
          <p className="small muted">Nothing pulled yet. Areas you pull are kept in data/live/ (outside the study’s data, and out of git).</p>
        ) : (
          <div className="live-list">
            {mine.map((a) => {
              const b = boxOf(a)
              const s = b ? sideKm(b) : null
              return (
                <article key={a.aoi} className="live-row">
                  <div className="stack gap-4">
                    <b>{prettyAoi(a.aoi)}</b>
                    <span className="xs muted num">
                      {a.dates.length} {a.dates.length === 1 ? 'date' : 'dates'}, {fmtDate(a.dates[0])}
                      {a.dates.length > 1 ? ` to ${fmtDate(a.dates[a.dates.length - 1])}` : ''}
                      {s ? ` · ${s[0].toFixed(1)} × ${s[1].toFixed(1)} km` : ''}
                    </span>
                  </div>
                  <div className="row gap-8 wrap">
                    <button type="button" className="btn small ghost" onClick={() => show(a)}>
                      Show on map
                    </button>
                    <OpenIn aoi={a.aoi} dates={a.dates.length} navigate={navigate} />
                  </div>
                </article>
              )
            })}
          </div>
        )}
      </section>
    </div>
  )
}
