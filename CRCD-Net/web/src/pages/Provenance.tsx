import { Play } from 'lucide-react'
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { ImageTile } from '../components/ImageTile'
import { SiteHeader, SiteSelect } from '../components/SiteHeader'
import { Callout, Disclosure, ErrorNote, LiveNote, Spinner } from '../components/ui'
import { ApiError, api, layerUrl, type Aoi, type ProvenanceResult, type SavedProvRun } from '../lib/api'
import { useAsync, useData } from '../lib/data'
import { fmtDate, fmtInt, fmtNum, fmtPct, isNum, prettyAoi } from '../lib/format'
import { isSavedRun, MAX_DATES, MIN_DATES, openerRun, pickDates, toggleDate } from '../lib/provenance'
import type { Navigate } from '../lib/router'
import { Ablation } from './provenance/Ablation'
import { Drill } from './provenance/Drill'
import { Maps } from './provenance/Maps'
import { Register } from './provenance/Register'
import { Timeline } from './provenance/Timeline'
import { rovingIndex } from './provenance/common'

const STATIC_DISCLAIMER =
  'Rule-based screening, not an evaluated result. The land-cover maps here come from the hand-set NDVI/SAR rule classifier and the fusion weights from hand-built reliability maps, not the trained models; persistence, sensor evidence, confidence and priority are rule-based scores. None of it was checked against a reference.'

type Tab = 'register' | 'drill' | 'maps' | 'ablation'

export function Provenance({ params, navigate }: { params: Record<string, string>; navigate: Navigate }) {
  const { aois, meta } = useData()
  const list = useMemo(
    () =>
      (aois.data?.aois ?? [])
        .filter((a) => a.dates.length >= MIN_DATES)
        .sort((a, b) => (a.split === b.split ? a.aoi.localeCompare(b.aoi) : a.split === 'val' ? -1 : 1)),
    [aois.data],
  )
  // the runs already in the cache: the page opens on one of them, and offers them wherever nothing has run yet
  const runs = useAsync((s) => api.provenanceRuns(s), [])
  const saved = useMemo(() => (runs.data?.runs ?? []).filter((r) => list.some((a) => a.aoi === r.aoi)), [runs.data, list])
  const asked = list.find((a) => a.aoi === params.aoi)
  const listing = runs.loading && !runs.data
  const opener = asked ? undefined : openerRun(saved)
  const aoi = asked ?? (listing ? undefined : (list.find((a) => a.aoi === opener?.aoi) ?? list[0]))
  const wantedDates = params.dates ?? opener?.dates.join(',')
  const dates = useMemo(() => (aoi ? pickDates(wantedDates, aoi.dates) : []), [aoi, wantedDates])
  const datesKey = dates.join(',')
  const set = useCallback(
    (p: Record<string, string | undefined>) => navigate('provenance', { aoi: aoi?.aoi, dates: datesKey, ...p }, true),
    [navigate, aoi?.aoi, datesKey],
  )

  // A cached run shows at once; a fresh one (about a minute on the CPU) waits for a click. When the list of cached
  // runs is known, a selection that is not in it is not asked for at all.
  const unsaved = !!aoi && !!runs.data && !isSavedRun(saved, aoi.aoi, dates)
  const peekable = !!aoi && !listing && !unsaved
  const peek = useAsync(peekable ? (s) => api.provenance({ aoi: aoi.aoi, dates, peek: true }, s) : null, [aoi?.aoi, datesKey, peekable])
  const [requested, setRequested] = useState<string | null>(null)
  const runKey = aoi ? `${aoi.aoi}|${datesKey}` : null
  const wantRun = requested !== null && requested === runKey
  const run = useAsync(wantRun ? (s) => api.provenance({ aoi: aoi!.aoi, dates }, s) : null, [runKey, wantRun])
  const notRunYet = unsaved || (peek.error instanceof ApiError && peek.error.status === 404)
  // a fresh run is in the cache now, so the list has one more
  const freshKey = run.data && !run.data.cached ? run.data.key : null
  const reloadRuns = runs.reload
  useEffect(() => {
    if (freshKey) reloadRuns()
  }, [freshKey, reloadRuns])
  const result: ProvenanceResult | null = run.data ?? peek.data

  const [elapsed, setElapsed] = useState(0)
  useEffect(() => {
    if (!run.loading) return
    const t0 = Date.now()
    setElapsed(0)
    const id = setInterval(() => setElapsed((Date.now() - t0) / 1000), 500)
    return () => clearInterval(id)
  }, [run.loading])

  const [tab, setTab] = useState<Tab>('register')
  const [hotspotId, setHotspotId] = useState<string | null>(null)
  useEffect(() => setHotspotId(null), [result?.key])

  if (aois.error)
    return (
      <div className="page">
        <ErrorNote error={aois.error} onRetry={aois.reload} />
      </div>
    )
  if (!aoi)
    return (
      <div className="page">
        {aois.loading || listing ? (
          <Spinner label="Loading sites…" />
        ) : (
          <Callout tone="warn">No site has two dates, and provenance needs at least two.</Callout>
        )}
      </div>
    )

  const openHotspot = (id: string) => {
    setHotspotId(id)
    setTab('drill')
  }
  const shown = result && result.settings.aoi === aoi.aoi ? result : null
  const canRun = !shown && notRunYet && !run.loading && !run.error

  return (
    <div className="page prov">
      <SiteHeader
        aoi={aoi}
        sub="Provenance across this site’s dates: what changed, when it began and whether it held."
        site={
          <SiteSelect
            aois={list}
            value={aoi.aoi}
            withheld={meta.data?.counts.test_withheld}
            onChange={(a) => navigate('provenance', { aoi: a }, true)}
          />
        }
        note={
          <div className="prov-caveat">
            <Callout tone="warn">
              <span>
                <b>Rule‑based screening, not an evaluated result.</b> Hand‑set rules, not the trained models, and never checked against a
                reference.
              </span>
              <Disclosure summary="What exactly is rule‑based">
                <p className="prov-prose">{shown?.disclaimer ?? STATIC_DISCLAIMER}</p>
              </Disclosure>
            </Callout>
            {aoi.split === 'live' && <LiveNote />}
          </div>
        }
      >
        <div className="field prov-dates">
          <span className="field-label" id="pv-dates-label">
            <span>
              Dates{' '}
              <span className="prov-hint">
                {dates.length} of {aoi.dates.length} picked, {MIN_DATES} to {MAX_DATES} real observations
              </span>
            </span>
          </span>
          <div className="date-picks" role="group" aria-labelledby="pv-dates-label">
            {aoi.dates.map((d) => {
              const on = dates.includes(d)
              const locked = (on && dates.length <= MIN_DATES) || (!on && dates.length >= MAX_DATES)
              return (
                <button
                  key={d}
                  type="button"
                  className="chip"
                  aria-pressed={on}
                  disabled={locked}
                  title={locked ? (on ? `At least ${MIN_DATES} dates` : `At most ${MAX_DATES} dates`) : undefined}
                  onClick={() => set({ dates: toggleDate(dates, d).join(',') })}
                >
                  {fmtDate(d)}
                </button>
              )
            })}
          </div>
        </div>
        {(canRun || run.loading) && (
          <button type="button" className="btn primary prov-run" disabled={run.loading} onClick={() => setRequested(runKey)}>
            {run.loading ? <span className="spinner" aria-hidden /> : <Play size={16} strokeWidth={2.2} aria-hidden />}
            {run.loading ? 'Running…' : 'Run provenance'}
          </button>
        )}
        <div className="prov-status" aria-live="polite">
          {run.loading ? (
            <p className="small muted">
              Screening {dates.length} dates of {prettyAoi(aoi.aoi)} with the rule‑based engine:{' '}
              <span className="num">{Math.floor(elapsed)} s</span>. A fresh run takes about a minute; the result is cached, so the next
              visit is instant.
            </p>
          ) : run.error ? (
            <ErrorNote error={run.error} onRetry={run.reload} />
          ) : !shown && (peek.loading || listing) ? (
            <Spinner label="Looking for a cached run…" />
          ) : canRun ? (
            <p className="small muted">
              Not run yet for these {dates.length} dates. Run builds the timeline, maps, hotspot register and ablation in about a minute;
              the result is cached after.
            </p>
          ) : !shown && peek.error ? (
            <ErrorNote error={peek.error} onRetry={peek.reload} />
          ) : null}
        </div>
      </SiteHeader>

      {shown && (
        <Report
          key={shown.key}
          result={shown}
          tab={tab}
          setTab={setTab}
          hotspotId={hotspotId}
          openHotspot={openHotspot}
          setHotspotId={setHotspotId}
        />
      )}
      {!shown && (canRun || run.loading) && (
        <BeforeRun aoi={aoi} dates={dates} saved={saved.filter((r) => r.aoi !== aoi.aoi)} navigate={navigate} />
      )}
    </div>
  )
}

/** Before a run: the images it will read, and the saved runs that open at once. */
function BeforeRun({ aoi, dates, saved, navigate }: { aoi: Aoi; dates: string[]; saved: SavedProvRun[]; navigate: Navigate }) {
  return (
    <section className="prov-sec" aria-labelledby="pv-before">
      <div className="prov-sec-head">
        <h2 id="pv-before" className="title-m">
          What a run will compare
        </h2>
        <p className="small faint">Sentinel‑2 true colour, each date with its own stretch</p>
      </div>
      <div className="prov-before" style={{ ['--n' as string]: dates.length }}>
        {dates.map((d) => (
          <ImageTile
            key={d}
            src={layerUrl(aoi.aoi, d, 's2_rgb')}
            alt={`Sentinel-2 image of ${prettyAoi(aoi.aoi)}, ${fmtDate(d)}`}
            caption={fmtDate(d)}
          />
        ))}
      </div>
      {saved.length > 0 && (
        <p className="prov-prose prov-saved">
          Already run, open at once:{' '}
          {saved.map((r, i) => (
            <span key={`${r.aoi}|${r.dates.join()}`}>
              {i > 0 && ', '}
              <a
                href={`#/provenance?aoi=${r.aoi}&dates=${r.dates.join(',')}`}
                onClick={(e) => {
                  e.preventDefault()
                  navigate('provenance', { aoi: r.aoi, dates: r.dates.join(',') }, true)
                }}
              >
                {prettyAoi(r.aoi)}
              </a>{' '}
              ({r.dates.length} dates)
            </span>
          ))}
          .
        </p>
      )}
    </section>
  )
}

const TABS: { id: Tab; label: string }[] = [
  { id: 'register', label: 'Hotspot register' },
  { id: 'drill', label: 'Hotspot detail' },
  { id: 'maps', label: 'Provenance maps' },
  { id: 'ablation', label: 'Ablation' },
]

function Report({
  result: r,
  tab,
  setTab,
  hotspotId,
  openHotspot,
  setHotspotId,
}: {
  result: ProvenanceResult
  tab: Tab
  setTab: (t: Tab) => void
  hotspotId: string | null
  openHotspot: (id: string) => void
  setHotspotId: (id: string) => void
}) {
  const ps = r.priority_summary
  const highish = (ps.critical_hotspots ?? 0) + (ps.high_hotspots ?? 0)
  const pers = r.map_shares.persistence
  const held = pers.filter((x) => x.id === 'Persistent' || x.id === 'Confirmed').reduce((s, x) => s + x.fraction, 0)
  const heldShare = r.moved_fraction > 0 ? held / r.moved_fraction : null
  const counts: Partial<Record<Tab, number>> = { register: r.hotspots_total, ablation: 7 }
  const tabEls = useRef<(HTMLButtonElement | null)[]>([])
  const onTabKey = (e: React.KeyboardEvent) => {
    const i = TABS.findIndex((t) => t.id === tab)
    const k = rovingIndex(e.key, i, TABS.length, true)
    if (k === null) return
    e.preventDefault()
    setTab(TABS[k].id)
    tabEls.current[k]?.focus()
  }
  return (
    <>
      <Timeline r={r} />

      <section className="prov-sec" aria-labelledby="pv-flagged">
        <div className="prov-sec-head">
          <h2 id="pv-flagged" className="title-m">
            What the rules flagged
          </h2>
          <p className="small faint">
            <span className="num">{r.settings.dates[0]}</span> to{' '}
            <span className="num">{r.settings.dates[r.settings.dates.length - 1]}</span>
          </p>
        </div>

        <div className="stat-row">
          <div className="stat">
            <span className="label">Changed, first to last date</span>
            <span className="value">
              {isNum(r.metrics.changed_area_hectares) ? fmtInt(r.metrics.changed_area_hectares) : '—'}
              <small> ha</small>
            </span>
            <span className="sub">{fmtPct(r.changed_fraction, 1)} of the site</span>
          </div>
          <div className="stat">
            <span className="label">Hotspots</span>
            <span className="value">{fmtInt(r.hotspots_total)}</span>
            <span className="sub">{fmtInt(highish)} rated high or critical</span>
          </div>
          <div className="stat">
            <span className="label">Held to the last date</span>
            <span className="value">{heldShare === null ? '—' : fmtPct(heldShare, 0)}</span>
            <span className="sub">of pixels that changed at any date</span>
          </div>
          <div className="stat">
            <span className="label">Mean confidence score</span>
            <span className="value">{fmtNum(r.confidence_breakdown.mean_composite_confidence, 2)}</span>
            <span className="sub">0 to 1, rule‑based, not a probability</span>
          </div>
        </div>

        <div className="utabs" role="tablist" aria-label="Hotspots, maps and ablation" onKeyDown={onTabKey}>
          {TABS.map((t, k) => (
            <button
              key={t.id}
              ref={(el) => {
                tabEls.current[k] = el
              }}
              type="button"
              role="tab"
              id={`ptab-${t.id}`}
              aria-selected={tab === t.id}
              aria-controls="prov-tabpanel"
              tabIndex={tab === t.id ? 0 : -1}
              onClick={() => setTab(t.id)}
            >
              {t.label}
              {counts[t.id] !== undefined && <span className="count">{counts[t.id]}</span>}
            </button>
          ))}
        </div>

        <div role="tabpanel" id="prov-tabpanel" aria-labelledby={`ptab-${tab}`}>
          {tab === 'register' && <Register r={r} onOpen={openHotspot} />}
          {tab === 'drill' && <Drill r={r} hotspotId={hotspotId} onPick={setHotspotId} />}
          {tab === 'maps' && <Maps r={r} />}
          {tab === 'ablation' && <Ablation r={r} />}
        </div>
      </section>

      <p className="prov-engine xs faint">
        Engine: {r.engine.classifier}; {r.engine.fusion}; evaluated: no. Run{' '}
        {r.cached ? 'read from the cache' : `in ${fmtNum(r.elapsed, 0)} s`} · key <span className="prov-code">{r.key}</span>
      </p>
    </>
  )
}
