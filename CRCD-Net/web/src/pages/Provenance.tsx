import { useCallback, useEffect, useMemo, useState } from 'react'
import { Facts } from '../components/charts'
import { Thumbs } from '../components/Print'
import { SiteHeader, SiteSelect } from '../components/SiteHeader'
import { Callout, Chip, Disclosure, Empty, ErrorNote, LinkList, LiveNote, Spinner, Takeaway } from '../components/ui'
import { ApiError, api, layerUrl, type Aoi, type ProvenanceResult, type ProvFrameImage, type ProvMapId, type SavedProvRun } from '../lib/api'
import { useAsync, useData } from '../lib/data'
import { fmtDate, fmtInt, fmtPct, isNum, prettyAoi } from '../lib/format'
import { boxPicture, heldShare, hotspotAt, isSavedRun, MAX_DATES, MIN_DATES, openerRun, pickDates, toggleDate } from '../lib/provenance'
import type { Navigate } from '../lib/router'
import { goTo } from '../lib/view'
import { SceneMap } from '../map/SceneMap'
import { Ablation } from './provenance/Ablation'
import { Drill } from './provenance/Drill'
import { DateReading, levelsOnMap, MapReading, MAPS } from './provenance/Maps'
import { Register } from './provenance/Register'
import { KINDS, Timeline, type Frame } from './provenance/Timeline'
import { Elapsed } from './explorer/Setup'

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
  const runs = useAsync((s) => api.provenanceRuns(s), [], 'prov-runs')
  const saved = useMemo(() => (runs.data?.runs ?? []).filter((r) => list.some((a) => a.aoi === r.aoi)), [runs.data, list])
  const asked = list.find((a) => a.aoi === params.aoi)
  const listing = runs.loading && !runs.data
  const opener = asked ? undefined : openerRun(saved)
  const aoi = asked ?? (listing ? undefined : (list.find((a) => a.aoi === opener?.aoi) ?? list[0]))
  // a saved run of the asked site opens before its default dates do
  const wantedDates = params.dates ?? opener?.dates.join(',') ?? saved.find((r) => r.aoi === asked?.aoi)?.dates.join(',')
  const dates = useMemo(() => (aoi ? pickDates(wantedDates, aoi.dates) : []), [aoi, wantedDates])
  const datesKey = dates.join(',')
  const set = useCallback(
    (p: Record<string, string | undefined>) => navigate('provenance', { aoi: aoi?.aoi, dates: datesKey, ...p }, true),
    [navigate, aoi?.aoi, datesKey],
  )

  // A cached run shows at once; a fresh one waits for a click. When the list of cached runs is known, a selection that
  // is not in it is not asked for at all.
  const runKey = aoi ? `${aoi.aoi}|${datesKey}` : ''
  const unsaved = !!aoi && !!runs.data && !isSavedRun(saved, aoi.aoi, dates)
  const peekable = !!aoi && !listing && !unsaved
  const peek = useAsync(peekable ? (s) => api.provenance({ aoi: aoi.aoi, dates, peek: true }, s) : null, [runKey, peekable], `prov|${runKey}`)
  const [requested, setRequested] = useState('')
  const [since, setSince] = useState(0)
  const wantRun = !!aoi && requested === runKey
  const run = useAsync(wantRun ? (s) => api.provenance({ aoi: aoi.aoi, dates }, s) : null, [runKey, wantRun])
  const notRunYet = unsaved || (peek.error instanceof ApiError && peek.error.status === 404)
  // a fresh run is in the cache now, so the list has one more
  const freshKey = run.data && !run.data.cached ? run.data.key : null
  const reloadRuns = runs.reload
  useEffect(() => {
    if (freshKey) reloadRuns()
  }, [freshKey, reloadRuns])

  if (aois.error || !aoi)
    return (
      <div className="page">
        {aois.error ? (
          <ErrorNote error={aois.error} onRetry={aois.reload} />
        ) : aois.loading || listing ? (
          <Spinner label="Loading the sites" />
        ) : (
          <Empty title="Nothing to compare">No site has images from two dates.</Empty>
        )}
      </div>
    )

  const same = (r: ProvenanceResult | null) => (r?.settings.aoi === aoi.aoi && r.settings.dates.join() === datesKey ? r : null)
  const result = same(run.data) ?? same(peek.data)
  const canRun = !result && notRunYet && !run.loading && !run.error

  return (
    <div className="page operate prov">
      <SiteHeader
        aoi={aoi}
        site={<SiteSelect aois={list} value={aoi.aoi} withheld={meta.data?.counts.test_withheld} onChange={(a) => navigate('provenance', { aoi: a }, true)} />}
        note={aoi.split === 'live' ? <LiveNote /> : undefined}
      />
      <Screening key={`${aoi.aoi}|${result?.key ?? 'none'}`} aoi={aoi} dates={dates} r={result}>
        <Callout tone="warn">
          <b>Rule‑based screening, not an evaluated result.</b> Hand‑set rules, not the trained models, and never checked against a reference.
        </Callout>
        <div className="field">
          <span className="field-label" id="pv-dates">
            Dates compared
          </span>
          <div className="date-picks" role="group" aria-labelledby="pv-dates">
            {aoi.dates.map((d) => {
              const on = dates.includes(d)
              const locked = (on && dates.length <= MIN_DATES) || (!on && dates.length >= MAX_DATES)
              return (
                <Chip
                  key={d}
                  mark
                  pressed={on}
                  disabled={locked || run.loading}
                  title={locked ? (on ? `At least ${MIN_DATES} dates` : `At most ${MAX_DATES} dates`) : undefined}
                  onClick={() => set({ dates: toggleDate(dates, d).join(',') })}
                >
                  {fmtDate(d)}
                </Chip>
              )
            })}
          </div>
        </div>
        {run.error ? (
          <ErrorNote error={run.error} onRetry={run.reload} />
        ) : result ? null : canRun || run.loading ? (
          <>
            <div className="bench-run">
              <button
                type="button"
                className="btn primary large"
                disabled={run.loading}
                aria-busy={run.loading}
                onClick={() => {
                  setSince(Date.now())
                  setRequested(runKey)
                }}
              >
                {run.loading ? 'Screening' : 'Screen these dates'}
              </button>
              <p aria-live="polite">{run.loading ? <Elapsed from={since}>{(s) => `${s} s so far, usually about a minute.`}</Elapsed> : 'Takes about a minute on this computer. The result is kept.'}</p>
            </div>
            <SavedRuns runs={saved.filter((r) => r.aoi !== aoi.aoi)} navigate={navigate} />
          </>
        ) : peek.error ? (
          <ErrorNote error={peek.error} onRetry={peek.reload} />
        ) : (
          <Spinner label="Opening the saved run" />
        )}
      </Screening>
    </div>
  )
}

function SavedRuns({ runs, navigate }: { runs: SavedProvRun[]; navigate: Navigate }) {
  if (!runs.length) return null
  return (
    <p className="field-hint">
      Already screened:{' '}
      <LinkList items={runs.map((r) => ({ key: `${r.aoi}|${r.dates.join()}`, label: prettyAoi(r.aoi), onClick: () => navigate('provenance', { aoi: r.aoi, dates: r.dates.join(',') }, true) }))} />
    </p>
  )
}

/** The picture on show, the strip of dates under it and what it says; after a run also the maps of the whole period and
 *  the hotspots. `children` are the controls. */
function Screening({ aoi, dates, r, children }: { aoi: Aoi; dates: string[]; r: ProvenanceResult | null; children: React.ReactNode }) {
  const { meta } = useData()
  const colors = meta.data?.classes ?? []
  const [map, setMap] = useState<ProvMapId>('priority')
  const [kind, setKind] = useState<ProvFrameImage>('optical')
  const [date, setDate] = useState<number | null>(r ? null : dates.length - 1) // null: a map of the whole period
  const [picked, setPicked] = useState(r?.hotspots[0]?.hotspot_id ?? '')
  const [boxed, setBoxed] = useState(false) // the box joins the map once someone picks a hotspot

  const frames: Frame[] = r ? r.frames : dates.map((d) => ({ date: d, images: { optical: layerUrl(aoi.aoi, d, 's2_rgb'), sar: layerUrl(aoi.aoi, d, 's1_false') } }))
  const at = date === null ? null : Math.min(date, frames.length - 1)
  const hot = r?.hotspots.find((h) => h.hotspot_id === picked)
  const last = frames[frames.length - 1]
  const place = prettyAoi(aoi.aoi)
  const def = MAPS.find((m) => m.id === map)!
  const kindName = KINDS.find((k) => k.id === kind)!.label
  const pick = (id: string) => {
    setPicked(id)
    setBoxed(true)
  }
  const mapOn = r !== null && at === null
  const key = mapOn ? levelsOnMap(r, map) : kind === 'landcover' ? colors.map((c) => ({ label: c.name, color: c.color })) : []

  return (
    <>
      <div className="bench">
        <div className="bench-main">
          <div className={r ? 'viewer' : undefined}>
            <SceneMap
              bounds={aoi.bounds}
              scene={aoi.aoi}
              label={`Map of ${place}`}
              pictures={[
                mapOn
                  ? { url: last.images.optical ?? null, label: `Satellite image, ${fmtDate(last.date)}`, dim: true }
                  : { url: frames[at ?? frames.length - 1]?.images[kind] ?? null, label: `${kindName}, ${fmtDate(frames[at ?? frames.length - 1].date)}`, pixels: kind === 'landcover' },
                { url: mapOn ? r.maps[map] : null, label: `${def.label}, over the satellite image`, pixels: true },
                { url: boxed && hot && r ? boxPicture(hot.bounding_box, r.shape) : null, label: hot ? `Box around hotspot ${hot.rank}` : '' },
              ]}
              onPick={
                r
                  ? (x, y) => {
                      const h = hotspotAt(r.hotspots, Math.floor(y * r.shape[0]), Math.floor(x * r.shape[1]))
                      if (h) pick(h.hotspot_id)
                    }
                  : undefined
              }
              strip={
                <>
                  <b>{place}</b>
                  {mapOn ? `${fmtDate(frames[0].date)} to ${fmtDate(last.date)}` : `${kindName}, ${fmtDate(frames[at ?? frames.length - 1].date)}`}
                </>
              }
            >
              {key.length > 0 && (
                <div className="map-key">
                  <ul className="legend" aria-label="What the colours mean">
                    {key.map((x) => (
                      <li key={x.label}>
                        <i className="swatch" style={{ background: x.color }} aria-hidden />
                        {x.label}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </SceneMap>
            {r && (
              <Thumbs
                label="Map of the whole period"
                items={MAPS.map((m) => ({ id: m.id, label: m.label, src: r.maps[m.id], under: r.frames[r.frames.length - 1].images.optical, pixels: true }))}
                value={mapOn ? map : ''}
                onChange={(id) => {
                  setMap(id as ProvMapId)
                  setDate(null)
                }}
              />
            )}
          </div>
          <Timeline
            frames={frames}
            kind={kind}
            setKind={(k) => {
              setKind(k)
              setDate((x) => x ?? frames.length - 1)
            }}
            at={at}
            setAt={setDate}
          />
        </div>

        <section className="bench-side" aria-labelledby="pv-title">
          <h2 id="pv-title">What the rules flag across the dates</h2>
          {children}
          {r && <Answer r={r} />}
          {mapOn ? <MapReading r={r} map={map} /> : r && <DateReading r={r} kind={kind} at={at ?? 0} colors={colors} />}
          {r && boxed && hot && (
            <p className="field-hint">
              In the box: {hot.previous_class.toLowerCase()} to {hot.current_class.toLowerCase()}, rank {hot.rank}.{' '}
              <button type="button" className="link" onClick={toHotspots}>
                Read about it below
              </button>
            </p>
          )}
        </section>
      </div>

      {r && (
        <>
          <section className="section ruled" aria-labelledby="hotspots">
            <div className="section-head">
              <div>
                <h2 id="hotspots">Hotspots</h2>
                <p>Patches of changed pixels, ranked by the average priority of their pixels. Pick one here or on the map.</p>
              </div>
            </div>
            {hot ? (
              <div className="hotspots">
                <Register r={r} picked={hot.hotspot_id} onPick={pick} />
                <Drill r={r} h={hot} colors={colors} />
              </div>
            ) : (
              <p>The rules found no hotspot on these dates.</p>
            )}
          </section>
          <section className="section prov-more" aria-label="More about this screening">
            <Disclosure summary="Land cover on each date" note="from the rules, share of the site">
              <ClassTable r={r} colors={colors} />
            </Disclosure>
            <Disclosure summary="What each step of the rules adds" note="seven stages, run on request">
              <Ablation r={r} />
            </Disclosure>
            <Disclosure summary="What is rule‑based here">
              <p className="note">{r.disclaimer}</p>
            </Disclosure>
          </section>
        </>
      )}
    </>
  )
}

function toHotspots() {
  goTo(document.getElementById('hotspots'))
}

function Answer({ r }: { r: ProvenanceResult }) {
  const [first, last] = [r.settings.dates[0], r.settings.dates[r.settings.dates.length - 1]]
  const top = (r.priority_summary.critical_hotspots ?? 0) + (r.priority_summary.high_hotspots ?? 0)
  const held = heldShare(r)
  const ha = r.metrics.changed_area_hectares
  return (
    <div className="answer">
      <Takeaway label="Result" claim={`The rules flag ${fmtPct(r.changed_fraction, 1)} of this site as changed between ${fmtDate(first)} and ${fmtDate(last)}.`} />
      <Facts
        rows={[
          ['Area', isNum(ha) ? `${fmtInt(ha)} ha` : '—'],
          ['Hotspots', `${fmtInt(r.hotspots_total)}, of which ${fmtInt(top)} high or critical`],
          ['Held', held === null ? 'nothing changed at any date' : `${fmtPct(held, 0)} of what changed at any date held to the last one`],
        ]}
      />
    </div>
  )
}

function ClassTable({ r, colors }: { r: ProvenanceResult; colors: { name: string; color: string }[] }) {
  return (
    <div className="table-wrap">
      <table className="table">
        <thead>
          <tr>
            <th>Class</th>
            {r.frames.map((f) => (
              <th key={f.date} className="num">
                {fmtDate(f.date)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {r.classes.map((c, i) => (
            <tr key={c}>
              <th scope="row">
                <span className="series">
                  <i className="swatch" style={{ background: colors.find((x) => x.name === c)?.color }} aria-hidden />
                  {c}
                </span>
              </th>
              {r.frames.map((f) => (
                <td key={f.date} className="num">
                  {fmtPct(f.class_fractions[i], 1)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
