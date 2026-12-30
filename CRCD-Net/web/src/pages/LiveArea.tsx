import { useEffect, useMemo, useRef, useState } from 'react'
import { Facts } from '../components/charts'
import { FadeImg } from '../components/ImageTile'
import { BasemapCredit, Print } from '../components/Print'
import { Callout, Disclosure, Segmented } from '../components/ui'
import { api, layerUrl, type BBox, type LiveJob, type LiveRealRequest } from '../lib/api'
import { useAsync, useData } from '../lib/data'
import { fmtDate, fmtInt, fmtLat, fmtLon, fmtSides, prettyAoi } from '../lib/format'
import { boxAround, boxOfName, boxProblem, datesProblem, defaultDates, liveNameOf, parsePoint, sideKm, spreadDates } from '../lib/live'
import { expectAnywhere } from '../lib/multidate'
import type { Navigate } from '../lib/router'
import { seasonAdvice } from '../lib/season'
import { goTo, touch } from '../lib/view'
import { GlobeMap } from '../map/GlobeMap'
import { isSearch, Job, OpenIn, running } from './live/Job'
import { RealClouds, steps } from './live/RealClouds'

const SIDES = ['1', '2', '3', '5'] as const
type Side = (typeof SIDES)[number]

const list = new Intl.ListFormat('en-GB', { type: 'conjunction' })
const span = (dates: string[]) =>
  dates.length === 1 ? `1 date, ${fmtDate(dates[0])}` : `${dates.length} dates, ${fmtDate(dates[0])} to ${fmtDate(dates[dates.length - 1])}`

export function LiveArea({ initialAoi = '', navigate }: { initialAoi?: string; navigate: Navigate }) {
  const { meta, aois, results } = useData()
  const expect = expectAnywhere(results.data?.multidate)
  const lim = meta.data?.live
  const reloadAois = aois.reload
  const all = useMemo(() => aois.data?.aois ?? [], [aois.data])
  const mine = useMemo(() => all.filter((a) => a.split === 'live').sort((a, b) => a.aoi.localeCompare(b.aoi)), [all])
  const real = useAsync((s) => api.realclouds(s), [], 'realclouds')
  const reloadReal = real.reload

  const [mode, setMode] = useState<'move' | 'draw'>('move')
  const [box, setBox] = useState<BBox | null>(null)
  const [focusBox, setFocusBox] = useState<BBox | null>(null)
  const [lat, setLat] = useState('')
  const [lon, setLon] = useState('')
  const [km, setKm] = useState<Side>('2')
  const [pointError, setPointError] = useState(false)
  const [picked, setPicked] = useState<{ start: string; end: string } | null>(null) // null: the usual dates for the box
  const [many, setMany] = useState<number | null>(null)
  const [chosen, setChosen] = useState(initialAoi) // the pulled area picked in the list
  const [job, setJob] = useState<LiveJob | null>(null)
  const [sending, setSending] = useState(false)
  const [sendError, setSendError] = useState<string | null>(null)
  const bench = useRef<HTMLDivElement>(null)
  const areas = useRef<HTMLElement>(null)

  // a reload keeps watching a job that is still running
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

  // ask after a running job every 1.5 s (reload is stable, so a re-render does not restart the timer)
  useEffect(() => {
    if (!job || !running(job)) return
    const t = window.setTimeout(async () => {
      try {
        const j = await api.liveJob(job.id)
        setJob(j)
        if (!running(j)) {
          setChosen(j.aoi)
          reloadAois() // the new area joins the site menus
          reloadReal() // and its real cloudy dates, after a search
        }
      } catch {
        setJob({ ...job, state: 'failed', error: 'The app’s server stopped answering. Dates that were finished are kept.' })
      }
    }, 1500)
    return () => window.clearTimeout(t)
  }, [job, reloadAois, reloadReal])

  const boxIssue = lim ? boxProblem(box, lim) : null
  const north = box ? (box[1] + box[3]) / 2 : undefined
  const { start, end } = picked ?? (lim ? defaultDates(lim, north) : { start: '', end: '' })
  const n = many ?? lim?.n_dates.default ?? 4
  const datesIssue = lim ? datesProblem(start, end, n, lim) : null
  const dates = spreadDates(start, end, n)
  const size = box ? sideKm(box) : null
  const existing = box ? all.find((a) => a.aoi === liveNameOf(box)) : undefined
  const busy = sending || running(job)
  const area = mine.find((a) => a.aoi === chosen) ?? mine[0]

  // a link that names an area (from the Explorer) opens at that area, once the list is here
  const wanted = useRef(initialAoi)
  const ready = !!lim && mine.length > 0
  useEffect(() => {
    if (!ready || !wanted.current) return
    const known = mine.some((a) => a.aoi === wanted.current)
    wanted.current = ''
    if (known) window.setTimeout(() => goTo(areas.current), 60) // after the shell has put the new page at its top
  }, [ready, mine])

  const place = (b: BBox) => {
    setBox(b)
    setFocusBox(b)
  }
  const usePoint = () => {
    const p = parsePoint(lat, lon)
    setPointError(!p)
    if (p) place(boxAround(p[0], p[1], Number(km)))
  }
  const send = async (go: () => Promise<LiveJob>) => {
    setSending(true)
    setSendError(null)
    try {
      setJob(await go())
    } catch (e) {
      setSendError((e as Error).message)
    } finally {
      setSending(false)
    }
  }
  /** Choose a pulled area and put its box on the map; from the list, bring the map into view first. */
  const show = (aoi: string, fromList = false) => {
    setChosen(aoi)
    const b = boxOfName(aoi)
    if (!b) return
    place(b)
    if (fromList) goTo(bench.current)
  }

  return (
    <div className="page operate live">
      <header className="live-head">
        <div>
          <h1>Any area</h1>
          <p className="lede">Get radar, optical images and land‑cover labels for a small box anywhere on Earth, then fill the clouds over it.</p>
        </div>
        <Callout tone="warn">
          <b>Outside the study.</b> The models were never trained on or evaluated for these areas, so scores here only illustrate.
          {expect && <> {expect}</>}
        </Callout>
      </header>

      <div className="bench" ref={bench}>
        <div className="bench-main">
          <div className="live-tools">
            <Segmented
              label="What a drag on the map does"
              size="small"
              value={mode}
              onChange={setMode}
              options={[
                { value: 'move', label: 'Move the globe' },
                { value: 'draw', label: 'Draw a box' },
              ]}
            />
            <p>
              {mode === 'draw'
                ? `Press and drag on the map. A side is ${lim?.min_side_km ?? 1} to ${lim?.max_side_km ?? 10} km, so zoom in close first.`
                : `Drag to turn it, ${touch() ? 'pinch' : 'scroll'} to zoom in on a place, then draw a box.`}
            </p>
          </div>
          <Print
            className="scene live-map"
            credit={<BasemapCredit />}
            strip={
              <span className="sites-key">
                <span className="split">
                  <i className="split-dot val" aria-hidden /> Validation site
                </span>
                <span className="split">
                  <i className="split-dot train" aria-hidden /> Training site
                </span>
                {mine.length > 0 && (
                  <span className="split">
                    <i className="split-dot live" aria-hidden /> Pulled area
                  </span>
                )}
              </span>
            }
          >
            <GlobeMap
              aois={all}
              label="Globe for choosing an area. A centre point can be typed instead."
              selected={existing?.aoi}
              onSelect={(a) => (mine.some((x) => x.aoi === a) ? show(a) : navigate('explorer', { aoi: a }))}
              cooperative={false}
              drawing={mode === 'draw'}
              box={box}
              boxOk={!boxIssue}
              onBox={(b) => {
                setBox(b)
                setPointError(false)
              }}
              focusBox={focusBox}
            />
          </Print>
        </div>

        <div className="bench-side">
          <section className="live-step" aria-labelledby="live-area">
            <h2 id="live-area">Area</h2>
            {size && box ? (
              <Facts
                rows={[
                  ['Size', `${fmtSides(size[0], size[1])}, ${size[0] * size[1] >= 100 ? fmtInt(size[0] * size[1]) : (size[0] * size[1]).toFixed(1)} km²`],
                  ['Centre', `${fmtLat((box[1] + box[3]) / 2, 4)}, ${fmtLon((box[0] + box[2]) / 2, 4)}`],
                ]}
              />
            ) : (
              <p>Draw a box on the map, or type its centre.</p>
            )}
            {box && boxIssue && (
              <p className="bad-text" role="status">
                {boxIssue}
              </p>
            )}
            <form
              className="live-point"
              aria-label="Place a box by its centre"
              onSubmit={(e) => {
                e.preventDefault()
                usePoint()
              }}
            >
              <div className="field-pair">
                <label className="field">
                  <span className="field-label">Latitude</span>
                  <input
                    className="input num"
                    inputMode="decimal"
                    placeholder="e.g. 17.425"
                    aria-invalid={pointError}
                    aria-describedby={pointError ? 'live-point-error' : undefined}
                    value={lat}
                    onChange={(e) => setLat(e.target.value)}
                  />
                </label>
                <label className="field">
                  <span className="field-label">Longitude</span>
                  <input
                    className="input num"
                    inputMode="decimal"
                    placeholder="e.g. 78.478"
                    aria-invalid={pointError}
                    aria-describedby={pointError ? 'live-point-error' : undefined}
                    value={lon}
                    onChange={(e) => setLon(e.target.value)}
                  />
                </label>
              </div>
              <div className="live-place">
                <Segmented label="Side of the box" size="small" value={km} onChange={setKm} options={SIDES.map((s) => ({ value: s, label: `${s} km` }))} />
                <button type="submit" className="btn small">
                  Place the box
                </button>
              </div>
              {pointError && (
                <p id="live-point-error" className="bad-text" role="alert">
                  Type a latitude from −56 to 84 and a longitude from −180 to 180, in decimal degrees.
                </p>
              )}
            </form>
          </section>

          <section className="live-step" aria-labelledby="live-dates">
            <h2 id="live-dates">Dates</h2>
            <div className="field-pair">
              <label className="field">
                <span className="field-label">From</span>
                <input className="input num" type="date" min={lim?.earliest} max={lim?.latest} value={start} aria-invalid={!!datesIssue} onChange={(e) => setPicked({ start: e.target.value, end })} />
              </label>
              <label className="field">
                <span className="field-label">To</span>
                <input className="input num" type="date" min={lim?.earliest} max={lim?.latest} value={end} aria-invalid={!!datesIssue} onChange={(e) => setPicked({ start, end: e.target.value })} />
              </label>
            </div>
            <div className="live-many">
              <span className="field-label" aria-hidden>
                How many
              </span>
              <Segmented label="Number of dates" size="small" value={String(n)} onChange={(v) => setMany(Number(v))} options={steps(lim?.n_dates.min ?? 2, lim?.n_dates.max ?? 6)} />
            </div>
            <p className={datesIssue ? 'bad-text' : 'field-hint'} aria-live="polite">
              {datesIssue ?? (dates.length > 0 && `${list.format(dates.map(fmtDate))}. ${seasonAdvice(dates, north)}`)}
            </p>
          </section>

          <div className="bench-run">
            <button
              type="button"
              className="btn primary large"
              disabled={!lim || !box || !!boxIssue || !!datesIssue || busy}
              aria-busy={busy && !isSearch(job)}
              onClick={() => box && send(() => api.liveStart({ bbox: box, start, end, n_dates: n }))}
            >
              {busy && !isSearch(job) ? 'Getting the images' : 'Get the images'}
            </button>
            <p>{existing ? `Already here: ${span(existing.dates)}. Only new dates are fetched.` : 'Takes a few minutes, from Google Earth Engine.'}</p>
          </div>
          {sendError && (
            <p className="bad-text" role="alert">
              {sendError}
            </p>
          )}
          {job && !isSearch(job) && <Job job={job} navigate={navigate} />}
        </div>
      </div>

      <section className="section ruled" aria-labelledby="live-mine" ref={areas}>
        <div className="section-head">
          <h2 id="live-mine">Your areas</h2>
        </div>
        {!area ? (
          <p>None yet. An area you get appears here and in the Site menu of the other pages.</p>
        ) : (
          <div className="hotspots">
            <ul className="areas">
              {mine.map((a) => {
                const b = boxOfName(a.aoi)
                const s = b && sideKm(b)
                return (
                  <li key={a.aoi} aria-current={a.aoi === area.aoi}>
                    <span className="areas-img">
                      <FadeImg src={layerUrl(a.aoi, a.dates[a.dates.length - 1], 's2_rgb')} alt="" lazy />
                    </span>
                    <div className="areas-name">
                      <button type="button" className="link" onClick={() => show(a.aoi, true)} title="Show on the map">
                        {prettyAoi(a.aoi)}
                      </button>
                      <p>
                        {span(a.dates)}
                        {s && `, ${fmtSides(s[0], s[1])}`}
                      </p>
                    </div>
                    <OpenIn aoi={a.aoi} dates={a.dates.length} navigate={navigate} />
                  </li>
                )
              })}
            </ul>
            {lim && (
              <RealClouds
                key={area.aoi}
                aoi={area.aoi}
                lim={lim}
                busy={busy}
                job={job}
                found={real.data?.pairs[area.aoi] ?? []}
                onStart={(req: LiveRealRequest) => send(() => api.liveRealClouds(req))}
                onNewest={() => send(() => api.liveNewest(area.aoi))}
                navigate={navigate}
              />
            )}
          </div>
        )}
      </section>

      <section className="section prov-more" aria-label="More about these areas">
        <Disclosure summary="How the images are made">
          <div className="stack gap-12">
            <p className="note">
              By the same recipe as the study’s data. For each date: the median of the cloud‑masked Sentinel‑2 images and of the speckle‑filtered
              Sentinel‑1 images within 45 days, and the nearest Dynamic World scene, on a 10 m grid. Most of the study’s sites are about 4.4 km
              wide, a few about 2 km.
            </p>
            <p className="note">
              A box that overlaps one of the study’s test sites is refused. Scores on these areas are agreement with Dynamic World, or with a
              clear image some days away. The files stay on this computer, in <span className="id">data/live/</span>.
            </p>
          </div>
        </Disclosure>
      </section>
    </div>
  )
}
