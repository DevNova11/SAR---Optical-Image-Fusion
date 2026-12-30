import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react'
import { Facts } from '../components/charts'
import { Thumbs } from '../components/Print'
import { SiteHeader, SiteSelect } from '../components/SiteHeader'
import { Chip, ClassLegend, Disclosure, Empty, ErrorNote, LiveNote, Segmented, Spinner, TableWrap, Takeaway } from '../components/ui'
import { api, layerUrl, type Aoi, type Hotspot, type ProvBarId, type ProvenanceResult, type ProvFrameImage, type ProvMapId, type ProvMeasured } from '../lib/api'
import { pickChangeAoi, useAsync, useData } from '../lib/data'
import { fmtDate, fmtInt, fmtPct, isNum, prettyAoi } from '../lib/format'
import { aboutSwaps, BARS, boxPicture, countsSwaps, fmtHa, hotspotAt, MAX_DATES, MIN_DATES, nameOf, offersSwaps, pickBar, pickDates, placeOf, recordFor, sameNetworks, stillThere, toggleDate } from '../lib/provenance'
import type { Navigate } from '../lib/router'
import { seasonNote } from '../lib/season'
import { provenanceSpot } from '../lib/spot'
import { goTo } from '../lib/view'
import { SceneMap } from '../map/SceneMap'
import { HowRight, Steps } from './provenance/Ablation'
import { Drill } from './provenance/Drill'
import { DateReading, levelsOnMap, MapReading, MAPS } from './provenance/Maps'
import { Register } from './provenance/Register'
import { KINDS, Timeline, type Frame } from './provenance/Timeline'

export function Provenance({ params, navigate }: { params: Record<string, string>; navigate: Navigate }) {
  const { aois, meta, results } = useData()
  const list = useMemo(() => (aois.data?.aois ?? []).filter((a) => a.dates.length >= MIN_DATES), [aois.data])
  // as on Change: without an explicit site, open on one where something is known to have changed
  const storyAois = useMemo(() => (results.data?.stories ?? []).flatMap((f) => f.stories.map((s) => s.aoi)), [results.data])
  const waiting = !params.aoi && results.loading
  const aoi = waiting ? undefined : pickChangeAoi(list, storyAois, params.aoi)
  const dates = useMemo(() => (aoi ? pickDates(params.dates, aoi.dates) : []), [aoi, params.dates])
  const bar = pickBar(params.bar)
  const swaps = countsSwaps(aoi?.split ?? 'val', params.swaps) // those between farmland and forest
  const key = `${aoi?.aoi}|${dates.join()}|${swaps}`
  const set = useCallback(
    (p: Record<string, string | undefined>) => navigate('provenance', { aoi: aoi?.aoi, dates: params.dates, bar: params.bar, swaps: params.swaps, ...p }, true),
    [navigate, aoi?.aoi, params.dates, params.bar, params.swaps],
  )
  const run = useAsync(aoi ? (s) => api.provenance({ aoi: aoi.aoi, dates, swaps }, s) : null, [key], `prov|${key}`)
  const measured = useAsync((s) => api.provenanceMeasured(s), [], 'prov-measured')

  if (aois.error || !aoi)
    return (
      <div className="page">
        {aois.error ? (
          <ErrorNote error={aois.error} onRetry={aois.reload} />
        ) : aois.loading || waiting ? (
          <Spinner label="Loading the sites" />
        ) : (
          <Empty title="Nothing to compare">No site has images from two dates.</Empty>
        )}
      </div>
    )

  const season = seasonNote(dates)
  // while the next answer is on its way the last one stays, dimmed, but never another site's
  const r = run.data?.settings.aoi === aoi.aoi ? run.data : null
  // the measured numbers hold for the networks they were measured with, and for as many dates
  const others = !!(r && measured.data && !sameNetworks(r, measured.data))
  const m = measured.data && !others ? recordFor(measured.data, r?.settings.dates.length ?? dates.length, r?.settings.swaps ?? swaps) : null

  return (
    <div className="page operate prov">
      <SiteHeader
        aoi={aoi}
        site={
          <SiteSelect
            aois={list}
            value={aoi.aoi}
            withheld={meta.data?.counts.test_withheld}
            onChange={(a) => navigate('provenance', { aoi: a, bar: params.bar, swaps: params.swaps }, true)}
          />
        }
        note={aoi.split === 'live' ? <LiveNote scores="change" right={m?.new_region?.bars[bar].right} /> : undefined}
      />
      <Reading key={aoi.aoi} aoi={aoi} dates={dates} bar={bar} r={r} m={m} unmeasured={others} busy={run.loading}>
        {aoi.dates.length > MIN_DATES && (
          <div className="field">
            <span className="field-label" id="pv-dates">
              Dates read
            </span>
            <div className="date-picks" role="group" aria-labelledby="pv-dates">
              {aoi.dates.map((d) => {
                const on = dates.includes(d)
                const locked = (on && dates.length <= MIN_DATES) || (!on && dates.length >= MAX_DATES)
                return (
                  <Chip
                    key={d}
                    pressed={on}
                    disabled={locked}
                    title={locked ? (on ? `At least ${MIN_DATES} dates` : `At most ${MAX_DATES} dates`) : undefined}
                    onClick={() => set({ dates: toggleDate(dates, d).join(',') })}
                  >
                    {fmtDate(d)}
                  </Chip>
                )
              })}
            </div>
            {season && <p className="field-hint">{season}</p>}
          </div>
        )}
        {season && aoi.dates.length <= MIN_DATES && <p className="field-hint">{season}</p>}
        <div className="field">
          <span className="field-label">How sure it has to be</span>
          <Segmented fill label="How sure it has to be" value={bar} onChange={(b) => set({ bar: b })} options={BARS.map((b) => ({ value: b.id, label: b.label }))} />
          <p className="field-hint">Shows places where a change is at least {fmtPct(BARS.find((b) => b.id === bar)!.from, 0)} likely.</p>
        </div>
        {r && offersSwaps(r, params.swaps) && (
          <div className="field">
            <p className="field-label on-paper">Swaps between farmland and forest</p>
            <div>
              <Chip pressed={!swaps} onClick={() => set({ swaps: !swaps === countsSwaps(aoi.split) ? undefined : swaps ? '0' : '1' })}>
                Leave out swaps between farmland and forest
              </Chip>
            </div>
            <p className="field-hint">{aboutSwaps(r, bar, measured.data)}</p>
          </div>
        )}
        {run.error ? (
          <ErrorNote error={run.error} onRetry={run.reload} />
        ) : (
          !r && (
            <div className="answer-wait">
              <Spinner label={`Reading ${dates.length} dates. This takes a few seconds.`} />
            </div>
          )
        )}
      </Reading>
    </div>
  )
}

/** The picture on show, the strip of dates under it and what it says; then the hotspots and how all this was measured.
 *  `children` are the controls. */
function Reading({
  aoi,
  dates,
  bar,
  r,
  m,
  unmeasured,
  busy,
  children,
}: {
  aoi: Aoi
  dates: string[]
  bar: ProvBarId
  r: ProvenanceResult | null
  m: ProvMeasured | null
  unmeasured: boolean
  busy: boolean
  children: ReactNode
}) {
  const { meta } = useData()
  const colors = meta.data?.classes ?? []
  const [map, setMap] = useState<ProvMapId>('likelihood')
  const [kind, setKind] = useState<ProvFrameImage>('optical')
  const [date, setDate] = useState<number | null>(null) // null: a map of the whole period, once there is one
  const [picked, setPicked] = useState<Hotspot | null>(null)
  useEffect(() => setDate(null), [r?.key])

  const frames: Frame[] = r ? r.frames : dates.map((d) => ({ date: d, images: { optical: layerUrl(aoi.aoi, d, 's2_rgb'), sar: layerUrl(aoi.aoi, d, 's1_false') } }))
  const end = frames.length - 1
  const at = date === null ? (r ? null : end) : Math.min(date, end)
  const frame = frames[at ?? end]
  const b = r?.bars[bar]
  const own = stillThere(b?.hotspots ?? [], picked) // boxed on the map once someone picks one
  const hot = own ?? b?.hotspots[0]
  const place = prettyAoi(aoi.aoi)
  const kindName = KINDS.find((k) => k.id === kind)!.label
  const mapOn = r !== null && at === null
  const levels = mapOn ? levelsOnMap(r, bar, map) : kind === 'landcover' ? colors.map((c) => ({ label: c.name, color: c.color })) : []
  const stale = busy ? ' stale' : ''

  return (
    <>
      <div className="bench" id="pv-map">
        <div className="bench-main">
          <div className={r ? 'viewer' : undefined}>
            <SceneMap
              bounds={aoi.bounds}
              scene={aoi.aoi}
              label={`Map of ${place}`}
              pictures={[
                mapOn
                  ? { url: frames[end].images.optical ?? null, label: `Satellite image, ${fmtDate(frames[end].date)}`, dim: true }
                  : { url: frame.images[kind] ?? null, label: `${kindName}, ${fmtDate(frame.date)}`, pixels: kind === 'landcover' },
                { url: mapOn ? b!.maps[map] : null, label: `${MAPS.find((x) => x.id === map)!.label}, over the satellite image`, pixels: true },
                { url: own && r ? boxPicture(own.bounding_box, r.shape) : null, label: own ? `Box around hotspot ${own.rank}` : '' },
              ]}
              onPick={
                b && r
                  ? (x, y) => {
                      const h = hotspotAt(b.hotspots, Math.floor(y * r.shape[0]), Math.floor(x * r.shape[1]))
                      if (h) setPicked(h)
                    }
                  : undefined
              }
              spot={r ? provenanceSpot(r, bar, colors) : undefined}
              strip={
                <>
                  <b>{place}</b>
                  {mapOn ? `${fmtDate(frames[0].date)} to ${fmtDate(frames[end].date)}` : `${kindName}, ${fmtDate(frame.date)}`}
                </>
              }
              legend={levels.length > 0 && <ClassLegend label="What the colours mean" classes={levels.map((x) => ({ name: x.label, color: x.color }))} />}
            />
            {b && (
              <Thumbs
                label="Map of the whole period"
                items={MAPS.map((x) => ({ id: x.id, label: x.label, src: b.maps[x.id], under: frames[end].images.optical, pixels: true }))}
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
              setDate((x) => x ?? end)
            }}
            at={at}
            setAt={setDate}
          />
        </div>

        <section className="bench-side" aria-labelledby="pv-title">
          <h2 id="pv-title">What changed over the years</h2>
          {children}
          {r && (
            <>
              <div className={`answer${stale}`} aria-busy={busy}>
                <Answer r={r} bar={bar} />
                <Record r={r} bar={bar} m={m} split={aoi.split} />
              </div>
              {own && (
                <p className="field-hint">
                  In the box: {nameOf(own).toLowerCase()}, {fmtHa(own.area_hectares)}, {fmtPct(own.likelihood, 0)} likely.{' '}
                  <button type="button" className="link" onClick={() => goTo(document.getElementById('hotspots'))}>
                    Look closer
                  </button>
                </p>
              )}
              {mapOn ? <MapReading r={r} bar={bar} map={map} unmeasured={unmeasured} /> : <DateReading r={r} kind={kind} at={at ?? 0} colors={colors} />}
            </>
          )}
        </section>
      </div>

      {r && b && (
        <>
          <section className={`section ruled${stale}`} aria-labelledby="hotspots">
            <div className="section-head">
              <div>
                <h2 id="hotspots">Hotspots</h2>
                <p>
                  Patches of at least 0.15 ha, those with the most expected change first. <span className="off-paper">Pick one here or on the map.</span>
                </p>
              </div>
            </div>
            {hot ? (
              <div className="hotspots">
                <Register r={r} bar={bar} picked={hot} onPick={setPicked} />
                <Drill
                  r={r}
                  bar={bar}
                  h={hot}
                  colors={colors}
                  onMap={() => {
                    setPicked(hot)
                    setDate(null)
                    goTo(document.getElementById('pv-map'))
                  }}
                />
              </div>
            ) : (
              <p>No patch is this likely to have changed.</p>
            )}
          </section>
          <section className="section prov-more" aria-label="More about this reading">
            <Disclosure summary="Land cover on each date" note={`${r.second ? 'two trained classifiers averaged' : `trained classifier${r.runs > 1 ? `, ${r.runs} runs averaged` : ''}`}, share of the site`}>
              <ClassTable r={r} colors={colors} />
            </Disclosure>
            {m && (
              <>
                <Disclosure summary="How often this is right" note={`measured on ${m.sites} validation sites`}>
                  <HowRight m={m} bar={bar} />
                </Disclosure>
                {r.settings.swaps && (
                  <Disclosure summary="What each step adds" note="from hand‑set rules to this likelihood">
                    <Steps m={m} />
                  </Disclosure>
                )}
              </>
            )}
          </section>
        </>
      )}
    </>
  )
}

function Answer({ r, bar }: { r: ProvenanceResult; bar: ProvBarId }) {
  const b = r.bars[bar]
  const { dates } = r.settings
  const span = `between ${fmtDate(dates[0])} and ${fmtDate(dates[dates.length - 1])}`
  if (b.shown_fraction < 0.0005) return <Takeaway label="Result" claim={`Nothing here is this likely to have changed ${span}.`} />
  const top = [...b.map_shares.kind].sort((x, y) => y.pixels - x.pixels)[0]
  const kind = top && top.id !== 'other' && top.fraction > 0.5 * b.shown_fraction ? r.legends.kind.find((k) => k.id === top.id)?.label : undefined
  return (
    <>
      <Takeaway label="Result" claim={`${fmtPct(b.shown_fraction, 1)} of ${placeOf(r)} looks changed ${span}${kind ? `, mostly ${kind.toLowerCase()}` : ''}.`} />
      <Facts
        rows={[
          ['Area', fmtHa(b.shown_hectares)],
          ['Hotspots', fmtInt(b.hotspots_total)],
        ]}
      />
    </>
  )
}

/** How often this setting is right: here, where Dynamic World has maps to compare with, and on the validation sites. */
function Record({ r, bar, m, split }: { r: ProvenanceResult; bar: ProvBarId; m: ProvMeasured | null; split: Aoi['split'] }) {
  const here = r.bars[bar].agreement
  const known = here && (here.right !== null || here.found !== null)
  if (!known && !m) return null
  const said = m?.bars[bar]
  const rows: [string, number | null | undefined, number | null | undefined][] = [
    ['Of what is shown, changed there too', here?.right, said?.right],
    ['Of what changed there, shown', here?.found, said?.found],
  ]
  // most of what it misses are such swaps, so it says how much it finds of the rest
  const rest = m?.beyond_swaps?.found[bar]
  if (isNum(rest) || isNum(here?.found_rest)) rows.push(['The same without swaps between farmland and forest', here?.found_rest, rest])
  return (
    <div>
      <table className="tally wraps">
        <thead>
          <tr>
            <th scope="col">On Dynamic World’s maps</th>
            {known && <th scope="col">Here</th>}
            {m && <th scope="col">{m.sites} validation sites</th>}
          </tr>
        </thead>
        <tbody>
          {rows.map(([name, on, val]) => (
            <tr key={name}>
              <th scope="row">{name}</th>
              {known && <td>{fmtPct(on ?? null, 0)}</td>}
              {m && <td>{fmtPct(val ?? null, 0)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="field-hint">
        That is agreement, not ground truth.
        {known && split === 'train' && ' The classifier trained on this site, which flatters it here.'}
      </p>
    </div>
  )
}

function ClassTable({ r, colors }: { r: ProvenanceResult; colors: { name: string; color: string }[] }) {
  return (
    <TableWrap label="Land cover on each date">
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
    </TableWrap>
  )
}
