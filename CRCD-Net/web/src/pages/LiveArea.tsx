import { Cloud, CloudDownload, Hand, LocateFixed, MapPin, SquareDashedMousePointer } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Callout, Disclosure, Segmented, Spinner } from '../components/ui'
import { api, type Aoi, type BBox, type LiveJob, type LiveLimits, type LiveRealRequest, type RealPair } from '../lib/api'
import { useAsync, useData } from '../lib/data'
import { fmtDate, fmtLat, fmtLon, prettyAoi } from '../lib/format'
import {
  boxAround,
  boxOfName,
  boxProblem,
  datesProblem,
  defaultDates,
  defaultRealWindow,
  liveNameOf,
  parsePoint,
  realWindowProblem,
  sideKm,
  spreadDates,
} from '../lib/live'
import type { Navigate } from '../lib/router'
import { GlobeMap } from '../map/GlobeMap'

const SIZES = ['1', '2', '3', '5'] as const
type Size = (typeof SIZES)[number]
const REDUCED = typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

const running = (j: LiveJob | null) => !!j && (j.state === 'queued' || j.state === 'running')

/** "4 dates · 28 Nov 2021 to 28 Nov 2025": words in the sans, the counts and dates as measurements. */
function DateSpan({ dates }: { dates: string[] }) {
  if (!dates.length) return <>no dates</>
  return (
    <>
      <span className="num">{dates.length}</span> {dates.length === 1 ? 'date' : 'dates'} · <span className="num">{fmtDate(dates[0])}</span>
      {dates.length > 1 && (
        <>
          {' '}
          to <span className="num">{fmtDate(dates[dates.length - 1])}</span>
        </>
      )}
    </>
  )
}

/** For a pulled area: search a window for real cloudy dates and export cloudy/clear pairs with the study's real-cloud
 *  tool, then open them in the Explorer's real-cloud mode. */
function RealCloudSearch({
  aoi,
  lim,
  busy,
  found,
  onStart,
  navigate,
}: {
  aoi: string
  lim: LiveLimits
  busy: boolean
  found: RealPair[]
  onStart: (req: LiveRealRequest) => void
  navigate: Navigate
}) {
  const [start, setStart] = useState(() => defaultRealWindow(lim).start)
  const [end, setEnd] = useState(() => defaultRealWindow(lim).end)
  const pr = lim.real?.pairs ?? { min: 1, max: 4, default: 2 }
  const [n, setN] = useState(pr.default)
  const issue = realWindowProblem(start, end, lim)
  return (
    <section className="live-real" aria-labelledby="live-real-title">
      <h2 id="live-real-title" className="field-label">
        Fill a real cloud here
      </h2>
      <p className="live-hint">
        Looks for real cloudy Sentinel‑2 dates (<span className="num">20–80%</span> cloud and shadow over the box) that have a clear date
        within <span className="num">15</span> days to check the fill against, and radar near them: how the study picked its{' '}
        <span className="num">24</span> real pairs.
      </p>
      {found.length > 0 && (
        <div className="live-real-found">
          <span className="small muted">Found before:</span>
          <RealDates aoi={aoi} dates={found.map((p) => p.t)} navigate={navigate} />
        </div>
      )}
      <div className="live-real-row">
        <label className="live-field">
          <span className="live-label">From</span>
          <input
            className="search num"
            type="date"
            min={lim.earliest}
            max={lim.latest}
            value={start}
            aria-invalid={!!issue}
            onChange={(e) => setStart(e.target.value)}
          />
        </label>
        <label className="live-field">
          <span className="live-label">To</span>
          <input
            className="search num"
            type="date"
            min={lim.earliest}
            max={lim.latest}
            value={end}
            aria-invalid={!!issue}
            onChange={(e) => setEnd(e.target.value)}
          />
        </label>
        <div className="live-field live-count">
          <span className="live-label" aria-hidden>
            Up to
          </span>
          <Segmented
            label="Real cloudy dates to find, at most"
            size="small"
            value={String(n)}
            onChange={(v) => setN(Number(v))}
            options={Array.from({ length: pr.max - pr.min + 1 }, (_, i) => {
              const v = String(pr.min + i)
              return { value: v, label: v }
            })}
          />
        </div>
      </div>
      {issue && (
        <p className="small warn-text" role="status">
          {issue}
        </p>
      )}
      <button type="button" className="btn block" disabled={busy || !!issue} onClick={() => onStart({ aoi, start, end, max_pairs: n })}>
        <Cloud size={16} aria-hidden /> {busy ? 'An Earth Engine job is running…' : 'Find real cloudy dates'}
      </button>
      <p className="live-hint">About 10 s per year searched, then about a minute per date found.</p>
    </section>
  )
}

/** The three workspaces a pulled area opens in; Change and Provenance need two dates. */
function OpenIn({ aoi, dates, navigate, primary }: { aoi: string; dates: number; navigate: Navigate; primary?: boolean }) {
  const two = dates >= 2
  const why = two ? undefined : 'Needs two dates'
  return (
    <div className="live-open" role="group" aria-label={`Open ${prettyAoi(aoi)}`}>
      <button type="button" className={`btn small${primary ? ' primary' : ''}`} onClick={() => navigate('explorer', { aoi })}>
        Explore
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

/** Buttons that open real cloudy dates of an area in the Explorer's real-cloud mode. */
function RealDates({ aoi, dates, navigate }: { aoi: string; dates: string[]; navigate: Navigate }) {
  return (
    <div className="live-open" role="group" aria-label={`Real cloudy dates of ${prettyAoi(aoi)}`}>
      {dates.map((t) => (
        <button key={t} type="button" className="btn small" onClick={() => navigate('explorer', { aoi, cloud: 'real', t })}>
          <Cloud size={14} aria-hidden /> <span className="num">{fmtDate(t)}</span>
        </button>
      ))}
    </div>
  )
}

/** The pull (or real-cloud search) in progress, or how it ended. */
function JobPanel({ job, navigate }: { job: LiveJob; navigate: Navigate }) {
  const real = job.kind === 'realclouds'
  const pct = job.total ? Math.round((job.done / job.total) * 100) : 0
  const failed = real ? [] : Object.entries(job.failed)
  const step =
    job.log[job.log.length - 1]?.replace(/^\d\d:\d\d:\d\d /, '') ??
    (real ? 'Starting the search for real clouds…' : 'Starting the Earth Engine pull…')
  const [from, to] = real ? (job.dates[0] ?? '').split('..') : []
  return (
    <section className="live-job" aria-label={real ? 'Real-cloud search' : 'Earth Engine pull'}>
      <div className="live-job-head">
        <b>{prettyAoi(job.aoi)}</b>
        <span className="small muted">
          {real ? (
            <>
              real clouds, <span className="num">{fmtDate(from)}</span> to <span className="num">{fmtDate(to)}</span>
            </>
          ) : (
            <>
              <span className="num">{job.done}</span> of <span className="num">{job.total}</span> dates
            </>
          )}
          {job.seconds !== null && (
            <>
              {' · '}
              <span className="num">{Math.round(job.seconds)} s</span>
            </>
          )}
        </span>
      </div>
      {!real && (
        <div
          className="live-progress"
          role="progressbar"
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={pct}
          aria-label="Pull progress"
        >
          <i style={{ width: `${pct}%` }} />
        </div>
      )}
      {running(job) && (
        <div className="live-step" title={step}>
          <Spinner label={step} />
        </div>
      )}
      {real && job.state === 'done' && job.result && (
        <>
          <p className="small" role="status">
            Found <span className="num">{job.result.pairs.length}</span> real cloudy {job.result.pairs.length === 1 ? 'date' : 'dates'}, each
            with a clear date nearby to check the fill against. Open one in the Explorer:
          </p>
          <RealDates aoi={job.aoi} dates={job.result.pairs} navigate={navigate} />
        </>
      )}
      {!real && job.state === 'done' && (
        <>
          <p className="small" role="status">
            Ready: <span className="num">{job.ok.length}</span> of <span className="num">{job.total}</span> dates
            {job.ok.length > 0 && <> ({job.ok.map((d) => fmtDate(d)).join(', ')})</>}.
          </p>
          <OpenIn aoi={job.aoi} dates={job.ok.length} navigate={navigate} primary />
        </>
      )}
      {job.state === 'failed' && (
        <p className="small error-text" role="alert">
          {job.error ?? 'The pull failed.'}
        </p>
      )}
      {failed.length > 0 && (
        <ul className="live-failed small">
          {failed.map(([d, why]) => (
            <li key={d}>
              <b className="num">{fmtDate(d)}</b> skipped: {why}
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

export function LiveArea({ navigate }: { navigate: Navigate }) {
  const { meta, aois } = useData()
  const lim = meta.data?.live
  const reloadAois = aois.reload
  const list = useMemo(() => aois.data?.aois ?? [], [aois.data])
  const mine = useMemo(() => list.filter((a) => a.split === 'live').sort((a, b) => a.aoi.localeCompare(b.aoi)), [list])
  const mapRef = useRef<HTMLElement>(null)
  const realList = useAsync((s) => api.realclouds(s), [])
  const reloadReal = realList.reload
  const realOf = (aoi: string): RealPair[] => realList.data?.pairs[aoi] ?? []

  const [mode, setMode] = useState<'move' | 'draw'>('move')
  const [box, setBox] = useState<BBox | null>(null)
  const [focusBox, setFocusBox] = useState<BBox | null>(null)
  const [lat, setLat] = useState('')
  const [lon, setLon] = useState('')
  const [km, setKm] = useState<Size>('2')
  const [pointError, setPointError] = useState(false)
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

  // poll a running pull every 1.5 s (reload is stable, so a re-render does not restart the timer)
  useEffect(() => {
    if (!job || !running(job)) return
    const t = window.setTimeout(async () => {
      try {
        const j = await api.liveJob(job.id)
        setJob(j)
        if (!running(j)) {
          reloadAois() // the new area joins the site lists
          reloadReal() // and its real cloudy dates, after a search
        }
      } catch (e) {
        setSendError(`Lost track of the pull: ${(e as Error).message}`)
        setJob({ ...job, state: 'failed', error: 'The API stopped answering; files it finished are kept.' })
      }
    }, 1500)
    return () => window.clearTimeout(t)
  }, [job, reloadAois, reloadReal])

  const boxIssue = lim ? boxProblem(box, lim) : null
  const datesIssue = lim ? datesProblem(start, end, n, lim) : null
  const preview = spreadDates(start, end, n)
  const size = box ? sideKm(box) : null
  const existing = box ? list.find((a) => a.aoi === liveNameOf(box)) : undefined
  const busy = sending || running(job)
  const canPull = !!lim && !!box && !boxIssue && !datesIssue && !busy
  const nMin = lim?.n_dates.min ?? 2
  const nMax = lim?.n_dates.max ?? 6

  const usePoint = () => {
    const p = parsePoint(lat, lon)
    setPointError(!p)
    if (!p) return
    const b = boxAround(p[0], p[1], Number(km))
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

  const findReal = async (req: LiveRealRequest) => {
    setSending(true)
    setSendError(null)
    try {
      setJob(await api.liveRealClouds(req))
    } catch (e) {
      setSendError((e as Error).message)
    } finally {
      setSending(false)
    }
  }

  /** Put a pulled area's box on the map and fly there; from the list below, bring the map into view first. */
  const show = (a: Aoi, scroll = false) => {
    const b = boxOfName(a.aoi)
    if (!b) return
    setBox(b)
    setFocusBox(b)
    if (scroll) mapRef.current?.scrollIntoView({ behavior: REDUCED ? 'auto' : 'smooth', block: 'nearest' })
  }

  return (
    <div className="page live-page">
      <header className="page-head live-head">
        <div>
          <h1 className="page-title">Any area</h1>
          <p className="page-sub">Pull Sentinel‑1, Sentinel‑2 and Dynamic World for any box on Earth.</p>
        </div>
        <fieldset className="live-dates" aria-describedby="live-dates-note">
          <legend className="sr-only">Dates to pull</legend>
          <label className="live-field">
            <span className="live-label">From</span>
            <input
              className="search num"
              type="date"
              min={lim?.earliest}
              max={lim?.latest}
              value={start}
              aria-invalid={!!datesIssue}
              onChange={(e) => setStart(e.target.value)}
            />
          </label>
          <label className="live-field">
            <span className="live-label">To</span>
            <input
              className="search num"
              type="date"
              min={lim?.earliest}
              max={lim?.latest}
              value={end}
              aria-invalid={!!datesIssue}
              onChange={(e) => setEnd(e.target.value)}
            />
          </label>
          <div className="live-field live-count">
            <span className="live-label" aria-hidden>
              Dates
            </span>
            <Segmented
              label="Number of dates"
              size="small"
              value={String(n)}
              onChange={(v) => setN(Number(v))}
              options={Array.from({ length: nMax - nMin + 1 }, (_, i) => {
                const v = String(nMin + i)
                return { value: v, label: v }
              })}
            />
          </div>
          <p id="live-dates-note" className="live-dates-note" aria-live="polite">
            {datesIssue ? (
              <span className="warn-text">{datesIssue}</span>
            ) : preview.length > 0 ? (
              <>
                Pulls{' '}
                {preview.map((d, i) => (
                  <span key={d}>
                    {i > 0 && ' · '}
                    {fmtDate(d)}
                  </span>
                ))}
              </>
            ) : null}
          </p>
        </fieldset>
      </header>

      <Callout tone="warn">
        <b>Outside the study:</b> never trained on or evaluated. Scores for these areas, on synthetic clouds or on real ones checked against a
        clear date nearby, are agreement with Dynamic World and a clear image: an illustration only, not evidence.
      </Callout>

      <div className="live-grid">
        <section ref={mapRef} className="live-map" aria-label="Map for drawing the area">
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
            spin={false}
            drawing={mode === 'draw'}
            box={box}
            boxOk={!boxIssue}
            onBox={(b) => {
              setBox(b)
              setPointError(false)
            }}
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
                  <Hand size={14} aria-hidden /> Drag to move, scroll to zoom, then Draw a box.
                </>
              )}
            </span>
          </div>
        </section>

        <aside className="live-side panel card" aria-label="Area and pull">
          <div className="live-inputs">
            <div className="live-block">
              <h2 className="field-label">Area</h2>
              {box && size ? (
                <dl className="kv">
                  <dt>Size</dt>
                  <dd>
                    {size[0].toFixed(2)} × {size[1].toFixed(2)} km · {(size[0] * size[1]).toFixed(1)} km²
                  </dd>
                  <dt>Centre</dt>
                  <dd>
                    {fmtLat((box[1] + box[3]) / 2, 4)} {fmtLon((box[0] + box[2]) / 2, 4)}
                  </dd>
                </dl>
              ) : (
                <p className="small muted">Draw a box on the map, or enter a centre point.</p>
              )}
              {box && boxIssue && (
                <p className="small warn-text" role="status">
                  {boxIssue}
                </p>
              )}
              {lim && (
                <p className="live-hint">
                  Each side{' '}
                  <span className="num">
                    {lim.min_side_km}–{lim.max_side_km} km
                  </span>
                  , at most <span className="num">{lim.max_area_km2} km²</span>. Most of the study’s sites are about{' '}
                  <span className="num">4.4 × 4.4 km</span>; a few are about <span className="num">2 × 2 km</span>.
                </p>
              )}
            </div>

            <form
              className="live-block"
              aria-labelledby="live-point-title"
              onSubmit={(e) => {
                e.preventDefault()
                usePoint()
              }}
            >
              <h2 id="live-point-title" className="field-label">
                Or a centre point
              </h2>
              <div className="live-latlon">
                <input
                  className="search num"
                  inputMode="decimal"
                  placeholder="Lat. e.g. 17.425"
                  aria-label="Latitude"
                  aria-invalid={pointError}
                  aria-describedby={pointError ? 'live-point-error' : undefined}
                  value={lat}
                  onChange={(e) => setLat(e.target.value)}
                />
                <input
                  className="search num"
                  inputMode="decimal"
                  placeholder="Lon. e.g. 78.478"
                  aria-label="Longitude"
                  aria-invalid={pointError}
                  aria-describedby={pointError ? 'live-point-error' : undefined}
                  value={lon}
                  onChange={(e) => setLon(e.target.value)}
                />
              </div>
              <div className="row gap-8 wrap">
                <Segmented
                  label="Box size"
                  size="small"
                  value={km}
                  onChange={setKm}
                  options={SIZES.map((s) => ({ value: s, label: `${s} km` }))}
                />
                <button type="submit" className="btn small">
                  <LocateFixed size={15} aria-hidden /> Use this point
                </button>
              </div>
              {pointError && (
                <p id="live-point-error" className="small warn-text" role="alert">
                  Enter a latitude from −56 to 84 and a longitude from −180 to 180, in decimal degrees.
                </p>
              )}
            </form>
          </div>

          <div className="live-act">
            {existing && (
              <p className="small muted">
                Pulled before (<DateSpan dates={existing.dates} />
                ). Dates already downloaded are reused.
              </p>
            )}
            <button type="button" className="btn primary block" disabled={!canPull} onClick={pull}>
              <CloudDownload size={17} aria-hidden />{' '}
              {sending ? 'Starting…' : running(job) ? 'A pull is running…' : 'Pull from Earth Engine'}
            </button>
            <p className="live-hint">This can take a few minutes.</p>
            {sendError && (
              <p className="small error-text" role="alert">
                {sendError}
              </p>
            )}
            {job && <JobPanel job={job} navigate={navigate} />}
            {existing && lim && (
              <RealCloudSearch
                key={existing.aoi}
                aoi={existing.aoi}
                lim={lim}
                busy={busy}
                found={realOf(existing.aoi)}
                onStart={findReal}
                navigate={navigate}
              />
            )}
            <div className="live-how">
              <Disclosure summary="How it works">
                <div className="live-how-body">
                  <ol>
                    <li>Drag the globe to a place and scroll to zoom in.</li>
                    <li>Switch to Draw a box and drag one out, or type a centre point and pick a size.</li>
                    <li>Check the dates at the top, then pull. Every date in the list is fetched.</li>
                    <li>Open the area in Explorer. Change and Provenance need at least two dates.</li>
                    <li>
                      To fill a real cloud rather than a synthetic one, pick a pulled area and use Fill a real cloud here: it finds real
                      cloudy dates and opens them in the Explorer’s real‑cloud mode.
                    </li>
                  </ol>
                  <p>
                    For each date the server takes a cloud‑masked Sentinel‑2 median and a speckle‑filtered Sentinel‑1 median over{' '}
                    <span className="num">±45</span> days, and the nearest Dynamic World scene, on the area’s UTM grid at{' '}
                    <span className="num">10 m</span>: the same recipe as the study’s data.
                  </p>
                  <p>
                    The same box always gets the same name, so dates already downloaded are reused. A box that overlaps a test site is
                    refused; the test sites are not shown in this app.
                  </p>
                  <p>
                    Pulled areas are saved in <span className="mono">data/live/</span>, outside the study’s data and out of git.
                  </p>
                </div>
              </Disclosure>
            </div>
          </div>
        </aside>
      </div>

      <section className="live-areas" aria-labelledby="live-areas-title">
        <h2 id="live-areas-title" className="title-s">
          Pulled areas {mine.length > 0 && <span className="num faint">{mine.length}</span>}
        </h2>
        {mine.length === 0 ? (
          <p className="small muted">Nothing pulled yet. A pulled area joins this list and every site list.</p>
        ) : (
          <ul className="live-list">
            {mine.map((a) => {
              const b = boxOfName(a.aoi)
              const s = b ? sideKm(b) : null
              return (
                <li key={a.aoi} className="live-row" aria-current={existing?.aoi === a.aoi ? 'true' : undefined}>
                  <div className="live-row-name">
                    <b>{prettyAoi(a.aoi)}</b>
                    <span className="small muted">
                      <DateSpan dates={a.dates} />
                      {s && (
                        <>
                          {' · '}
                          <span className="num">
                            {s[0].toFixed(1)} × {s[1].toFixed(1)} km
                          </span>
                        </>
                      )}
                    </span>
                  </div>
                  <div className="live-row-actions">
                    <button type="button" className="btn small ghost" onClick={() => show(a, true)}>
                      <MapPin size={14} aria-hidden /> Show on map
                    </button>
                    <OpenIn aoi={a.aoi} dates={a.dates.length} navigate={navigate} />
                    {realOf(a.aoi).length > 0 && (
                      <button
                        type="button"
                        className="btn small"
                        title={`${realOf(a.aoi).length} real cloudy ${realOf(a.aoi).length === 1 ? 'date' : 'dates'} found`}
                        onClick={() => navigate('explorer', { aoi: a.aoi, cloud: 'real', t: realOf(a.aoi).at(-1)?.t })}
                      >
                        <Cloud size={14} aria-hidden /> Real cloud
                      </button>
                    )}
                  </div>
                </li>
              )
            })}
          </ul>
        )}
      </section>
    </div>
  )
}
