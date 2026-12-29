import { Download, Play, ScanLine } from 'lucide-react'
import { useCallback, useEffect, useMemo, useState } from 'react'
import { CompositionBars, DivergingBars, TransitionMatrix } from '../components/charts'
import { SiteHeader, SiteSelect } from '../components/SiteHeader'
import { Swipe } from '../components/Swipe'
import { Callout, Caveat, Disclosure, ErrorNote, FigTitle, LiveNote, Segmented, Spinner } from '../components/ui'
import { api, layerUrl, type Aoi, type ChangeResult, type ChangeSource, type ChangeType } from '../lib/api'
import { pickChangeAoi, useAsync, useData } from '../lib/data'
import { fmtDate, fmtKm2, fmtNum, fmtPct, fmtPp, isNum, prettyAoi } from '../lib/format'
import type { Navigate } from '../lib/router'
import { SceneMap } from '../map/SceneMap'

const TYPES: ChangeType[] = ['urban_gain', 'forest_loss', 'water_change']

export function Change({ params, navigate }: { params: Record<string, string>; navigate: Navigate }) {
  const { meta, aois, results } = useData()
  const list = useMemo(() => (aois.data?.aois ?? []).filter((a) => a.dates.length >= 2), [aois.data])
  const storyAois = useMemo(() => (results.data?.stories ?? []).flatMap((f) => f.stories.map((s) => s.aoi)), [results.data])
  // without an explicit site, wait for the change stories so the page opens on a site where something changed
  const waitingForStories = !params.aoi && results.loading
  const aoi = waitingForStories ? undefined : pickChangeAoi(list, storyAois, params.aoi)
  const dates = aoi?.dates ?? []
  const d1 = params.d1 && dates.includes(params.d1) ? params.d1 : dates[0]
  const d2Raw = params.d2 && dates.includes(params.d2) ? params.d2 : dates[dates.length - 1]
  const d2 = d2Raw === d1 ? dates.find((d) => d !== d1) : d2Raw
  const source: ChangeSource = params.source === 'classifier' ? 'classifier' : 'dw'
  const [classifierRequested, setClassifierRequested] = useState(false)
  const [view, setView] = useState<'lc' | 'optical'>('lc')

  const set = useCallback(
    (p: Record<string, string | undefined>) => navigate('change', { aoi: aoi?.aoi, d1, d2, source, ...p }, true),
    [navigate, aoi?.aoi, d1, d2, source],
  )

  // Dynamic World change is cheap (no model): run it straight away. The classifier source runs inference on two
  // scenes, so it waits for a click (the CPU is shared with the training program).
  const go = !!aoi && !!d1 && !!d2 && (source === 'dw' || classifierRequested)
  const change = useAsync(go ? (s) => api.change({ aoi: aoi!.aoi, d1: d1!, d2: d2!, source }, s) : null, [aoi?.aoi, d1, d2, source, go])
  useEffect(() => setClassifierRequested(false), [aoi?.aoi, d1, d2, source])

  const story = useMemo(() => {
    for (const f of results.data?.stories ?? []) {
      const s = f.stories.find((x) => x.aoi === aoi?.aoi)
      if (s) return { ...s, file: f.name }
    }
    return null
  }, [results.data, aoi?.aoi])

  if (aois.error)
    return (
      <div className="page change-page">
        <ErrorNote error={aois.error} onRetry={aois.reload} />
      </div>
    )
  if (!aoi || !d1 || !d2)
    return (
      <div className="page change-page">
        {aois.loading || waitingForStories ? (
          <Spinner label="Loading sites…" />
        ) : (
          <Callout tone="warn">No site has two dates to compare.</Callout>
        )}
      </div>
    )

  const r = change.data
  const classes = meta.data?.classes ?? []
  // the story's Dynamic World delta against the same class's net change in Fig. 3 (pixels labelled at both dates)
  const storyIdx = story && r ? r.classes.indexOf(story.class ?? '') : -1
  const storyFig3 =
    storyIdx >= 0 && r && isNum(r.fractions.t1[storyIdx]) && isNum(r.fractions.t2[storyIdx])
      ? r.fractions.t2[storyIdx]! - r.fractions.t1[storyIdx]!
      : null
  const storyGap = story && storyFig3 !== null && isNum(story.dw_delta) ? Math.abs(story.dw_delta - storyFig3) : null
  const nothingChanged = r !== null && r.changed_fraction < 0.0005
  const storySites = list.filter((a) => storyAois.includes(a.aoi) && a.aoi !== aoi.aoi)
  const otherStories = nothingChanged && storySites.length > 0 && (
    <>
      Sites with a known change story:{' '}
      {storySites.map((a, i) => (
        <span key={a.aoi}>
          {i > 0 && ', '}
          <a
            href={`#/change?aoi=${a.aoi}`}
            onClick={(e) => {
              e.preventDefault()
              navigate('change', { aoi: a.aoi, source }, true)
            }}
          >
            {prettyAoi(a.aoi)}
          </a>
        </span>
      ))}
      .
    </>
  )
  const top = r?.top_changes[0]

  return (
    <div className="page change-page">
      <SiteHeader
        aoi={aoi}
        sub="Land‑cover change between two dates"
        site={
          <SiteSelect
            aois={list.filter((a) => a.dates.length >= 2 || a.aoi === aoi.aoi)}
            value={aoi.aoi}
            withheld={meta.data?.counts.test_withheld}
            onChange={(a) => navigate('change', { aoi: a, source }, true)}
          />
        }
      >
        <div className="field">
          <span className="field-label">From</span>
          <Segmented
            label="First date"
            value={d1}
            onChange={(v) => set({ d1: v, d2: v === d2 ? undefined : d2 })}
            options={dates.slice(0, -1).map((d) => ({ value: d, label: fmtDate(d) }))}
          />
        </div>
        <div className="field">
          <span className="field-label">To</span>
          <Segmented
            label="Second date"
            value={d2}
            onChange={(v) => set({ d2: v })}
            options={dates.filter((d) => d > d1).map((d) => ({ value: d, label: fmtDate(d) }))}
          />
        </div>
        <div className="field">
          <span className="field-label">Land‑cover maps from</span>
          <Segmented
            label="Source of the land-cover maps"
            value={source}
            onChange={(v) => set({ source: v })}
            options={[
              { value: 'dw', label: 'Dynamic World' },
              { value: 'classifier', label: 'Trained classifier' },
            ]}
          />
        </div>
        {/* a new date pair keeps the old figures on screen (dimmed) until the new ones arrive */}
        {change.loading && r && (
          <span className="change-busy">
            <Spinner label="Updating…" />
          </span>
        )}
      </SiteHeader>
      {aoi.split === 'live' && <LiveNote />}

      {/* the answer first: the site's change story, or how much changed */}
      {story ? (
        <section className="change-verdict" aria-label="Change story" aria-live="polite">
          <p className="change-claim">
            {story.class ?? 'The tracked class'}{' '}
            {story.expected_sign === 1 ? 'should grow' : story.expected_sign === -1 ? 'should shrink' : 'is tracked'} here between{' '}
            {story.first ? fmtDate(story.first) : 'the first date'} and {story.last ? fmtDate(story.last) : 'the last date'}, and the
            classifier {story.pass ? 'gets the direction right' : 'gets the direction wrong'}.
          </p>
          <p className="change-facts">
            Classifier <span className="num">{fmtPp(story.clf_delta)}</span>, Dynamic World{' '}
            <span className="num">{fmtPp(story.dw_delta)}</span>
            {story.held_out ? '. This site was held out from that model.' : '. The classifier saw this site in training, so this is no test of it.'}
          </p>
          {storyGap !== null && storyGap > 0.05 && (
            <p className="change-prose">
              <b>Read this with care.</b> Those shares count each date’s own labelled pixels. Counting only the pixels labelled at both
              dates, as Figs. 3 and 4 do, Dynamic World reads <span className="num">{fmtPp(storyFig3)}</span>: it labels much more of this
              site at one date than at the other.
            </p>
          )}
          <Disclosure summary="How the story check works">
            <p className="change-prose">
              The story check (saved in <span className="mono">logs/{story.file}</span>) compares each date's class share of its own
              labelled pixels; Figs. 3 and 4 count only pixels labelled at both dates.
            </p>
          </Disclosure>
          {nothingChanged && (
            <p className="change-prose">
              <b>No pixel changed class between these dates here.</b> {otherStories}
            </p>
          )}
        </section>
      ) : (
        r && (
          <section className="change-verdict" aria-label="Change summary" aria-live="polite" aria-busy={change.loading}>
            {nothingChanged ? (
              <>
                <p className="change-claim">No pixel changed class between these dates here.</p>
                {otherStories && <p className="change-prose">{otherStories}</p>}
              </>
            ) : (
              <>
                <p className="change-claim">
                  <span className="num">{fmtPct(r.changed_fraction, 1)}</span> of {r.settings.source === 'dw' ? 'labelled' : 'valid'} pixels
                  changed class between {fmtDate(r.settings.d1)} and {fmtDate(r.settings.d2)}.
                </p>
                {top && (
                  <p className="change-facts">
                    Largest move: {top.from} → {top.to}, <span className="num">{fmtPct(top.fraction, 2)}</span> of pixels.
                  </p>
                )}
              </>
            )}
          </section>
        )
      )}

      {r ? (
        <ChangeFigures r={r} aoi={aoi} classes={classes} view={view} setView={setView} busy={change.loading} />
      ) : (
        <div className="change-pending">
          {change.error ? (
            <ErrorNote error={change.error} onRetry={change.reload} />
          ) : change.loading ? (
            <Spinner label={source === 'dw' ? 'Comparing the two label maps…' : 'Classifying both dates…'} />
          ) : (
            source === 'classifier' &&
            !classifierRequested && (
              <>
                <button className="btn primary" onClick={() => setClassifierRequested(true)}>
                  <Play size={18} aria-hidden /> Classify both dates
                </button>
                <span className="change-prose">
                  Runs the trained classifier on the two cloud‑free scenes ({meta.data?.threads ?? 2} CPU threads), then scores its change
                  against Dynamic World.
                </span>
              </>
            )
          )}
        </div>
      )}

      <Baseline key={`${aoi.aoi}|${d1}|${d2}`} aoi={aoi} d1={d1} d2={d2} />
    </div>
  )
}

/** Fig. 1–4, the readout row, the agreement table and the one caveat, for one computed change. */
function ChangeFigures({
  r,
  aoi,
  classes,
  view,
  setView,
  busy,
}: {
  r: ChangeResult
  aoi: Aoi
  classes: { name: string; color: string }[]
  view: 'lc' | 'optical'
  setView: (v: 'lc' | 'optical') => void
  busy: boolean
}) {
  return (
    <div className="change-results" aria-busy={busy}>
      <div className="change-top">
        <section className="change-fig" aria-labelledby="c-fig1">
          <div className="change-fighead">
            <FigTitle n={1} id="c-fig1">
              {fmtDate(r.settings.d1)} against {fmtDate(r.settings.d2)}
            </FigTitle>
            <Segmented
              size="small"
              label="Swipe view"
              value={view}
              onChange={setView}
              options={[
                { value: 'lc', label: 'Land cover' },
                { value: 'optical', label: 'Optical' },
              ]}
            />
          </div>
          <Swipe
            before={view === 'lc' ? r.images.t1 : layerUrl(aoi.aoi, r.settings.d1, 's2_rgb')}
            after={view === 'lc' ? r.images.t2 : layerUrl(aoi.aoi, r.settings.d2, 's2_rgb')}
            beforeLabel={fmtDate(r.settings.d1)}
            afterLabel={fmtDate(r.settings.d2)}
          />
          {view === 'lc' ? (
            <div className="legend" aria-label="Land-cover classes">
              {classes.map((c) => (
                <span key={c.name}>
                  <i className="swatch" style={{ background: c.color }} aria-hidden />
                  {c.name}
                </span>
              ))}
              <span>Dark: {r.settings.source === 'dw' ? 'no confident label' : 'no data'}</span>
            </div>
          ) : (
            <p className="change-prose">Drag the divider, or focus it and use the arrow keys. Maps: {r.maps}.</p>
          )}
        </section>
        <section className="change-fig" aria-labelledby="c-fig2">
          <div className="change-fighead">
            <FigTitle n={2} id="c-fig2">
              Where it changed, on satellite imagery
            </FigTitle>
          </div>
          <div className="map-frame change-square">
            <SceneMap
              bounds={aoi.bounds}
              overlay={r.images.change}
              opacity={0.95}
              label={`Change map of ${prettyAoi(aoi.aoi)} on satellite imagery`}
            />
          </div>
          <div className="legend" aria-label="Change types">
            {r.change_legend.map((c) => (
              <span key={c.type}>
                <i className="swatch" style={{ background: c.color }} aria-hidden />
                {c.label}
              </span>
            ))}
            <span>Grey veil: unchanged</span>
          </div>
        </section>
      </div>

      <div className="stat-row" aria-label="How much changed">
        <Stat
          label="Pixels that changed class"
          value={fmtPct(r.changed_fraction, 1)}
          sub={
            isNum(r.area_km2)
              ? `${fmtKm2(r.changed_fraction * r.area_km2)} of ${fmtKm2(r.area_km2)} ${r.settings.source === 'dw' ? 'labelled' : 'valid'} (${r.n_pixels.toLocaleString('en-US')} pixels)`
              : `of ${r.n_pixels.toLocaleString('en-US')} ${r.settings.source === 'dw' ? 'labelled' : 'valid'} pixels`
          }
        />
        {TYPES.map((t) => {
          const lg = r.change_legend.find((x) => x.type === t)
          const a = r.agreement?.[t]
          const km2 = isNum(r.area_km2) ? ` · ${fmtKm2(r.by_type[t] * r.area_km2)}` : ''
          return (
            <Stat
              key={t}
              label={lg?.label ?? t}
              swatch={lg?.color}
              value={fmtPct(r.by_type[t], 1)}
              sub={a ? `F1 against DW change ${fmtNum(a.f1, 2)} · DW ${fmtPct(a.dw_fraction, 1)}` : `share of pixels${km2}`}
            />
          )
        })}
      </div>

      <div className="change-download">
        <a
          className="btn small"
          href={`/api/web/change/${r.key}/download.zip`}
          download
          title={
            r.geotiffs?.length
              ? 'Both maps as PNG and GeoTIFF (on the input image\'s grid), a change-type and a from-to transition GeoTIFF, the transitions and class shares as CSV, and a README'
              : 'The maps as PNG, the transitions and class shares as CSV, and a README'
          }
        >
          <Download size={15} aria-hidden /> {r.geotiffs?.length ? 'Download: maps, tables, GeoTIFFs (ZIP)' : 'Download: maps and tables (ZIP)'}
        </a>
      </div>

      <div className="change-detail">
        <section className="panel card stack gap-12" aria-labelledby="c-fig3">
          <FigTitle n={3} id="c-fig3" small>
            Class mix, before and after
          </FigTitle>
          <CompositionBars
            ariaLabel="Class fractions at both dates"
            classes={classes}
            rows={[
              { name: fmtDate(r.settings.d1), values: r.fractions.t1 },
              { name: fmtDate(r.settings.d2), values: r.fractions.t2 },
            ]}
          />
          <h3 className="title-s change-subhead">Net change per class</h3>
          <DivergingBars
            ariaLabel="Change in class fraction, percentage points"
            rows={classes.map((c, i) => {
              const a = r.fractions.t1[i]
              const b = r.fractions.t2[i]
              return {
                name: c.name,
                color: c.color,
                value: isNum(a) && isNum(b) ? b - a : null,
                tip: [
                  [fmtDate(r.settings.d1), fmtPct(a, 1)],
                  [fmtDate(r.settings.d2), fmtPct(b, 1)],
                ],
              }
            })}
          />
        </section>
        <section className="panel card stack gap-12" aria-labelledby="c-fig4">
          <FigTitle n={4} id="c-fig4" small>
            Where each class went
          </FigTitle>
          <TransitionMatrix classes={r.classes} matrix={r.transitions} colors={classes.map((c) => c.color)} />
          {r.top_changes.length > 0 && (
            <div className="telemetry">
              <h3 className="title-s change-subhead">Largest transitions</h3>
              {r.top_changes.map((t) => (
                <div className="t-line" key={`${t.from}-${t.to}`}>
                  <span className="t-key">
                    {t.from} → {t.to}
                  </span>
                  <span className="t-val">{fmtPct(t.fraction, 2)}</span>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>

      {r.agreement && (
        <section className="panel card stack gap-12" aria-labelledby="c-tab1">
          <h2 id="c-tab1" className="fig-title small">
            <span className="fig-no">Table 1</span>Classifier change against Dynamic World change
          </h2>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Change type</th>
                  <th className="num">Precision</th>
                  <th className="num">Recall</th>
                  <th className="num">F1</th>
                  <th className="num">Area ratio</th>
                  <th className="num">Classifier share</th>
                  <th className="num">DW share</th>
                </tr>
              </thead>
              <tbody>
                {TYPES.map((t) => {
                  const a = r.agreement![t]
                  return (
                    <tr key={t}>
                      <td>{r.change_legend.find((x) => x.type === t)?.label}</td>
                      <td className="num">{fmtNum(a.precision, 2)}</td>
                      <td className="num">{fmtNum(a.recall, 2)}</td>
                      <td className="num">{fmtNum(a.f1, 2)}</td>
                      <td className="num">{fmtNum(a.area_ratio, 2)}</td>
                      <td className="num">{fmtPct(r.by_type[t], 1)}</td>
                      <td className="num">{fmtPct(a.dw_fraction, 1)}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <Caveat>
        {r.settings.source === 'dw' ? (
          <>
            <b>Dynamic World labels, not ground truth.</b> They are weak labels from a pretrained model, and they flicker from date to date.
          </>
        ) : (
          <>
            <b>Agreement with Dynamic World, not ground truth.</b> Dynamic World change includes its own date‑to‑date flicker, so perfect
            agreement is neither expected nor desirable.
          </>
        )}
      </Caveat>
    </div>
  )
}

/** The August dashboard's 2-date analysis: blend radar and optical per date, difference the blends, Otsu threshold. */
function Baseline({ aoi, d1, d2 }: { aoi: Aoi; d1: string; d2: string }) {
  const [asked, setAsked] = useState(false)
  const b = useAsync(asked ? (s) => api.baseline({ aoi: aoi.aoi, d1, d2 }, s) : null, [aoi.aoi, d1, d2, asked])
  const r = b.data
  return (
    <section className="change-baseline" aria-labelledby="c-base">
      <div className="stack gap-8">
        <h2 id="c-base" className="fig-title">
          <span className="fig-no">Baseline</span>Pixel difference: radar and optical blended, Otsu threshold
        </h2>
        {/* the server's baseline disclaimer, said once here instead of again under the results */}
        <p className="change-prose">
          Each date's radar and optical are blended 50/50, the two blends are subtracted, and Otsu's threshold splits changed from
          unchanged. It finds any change in brightness (season, moisture, haze), not land‑cover change, and was never checked against a
          reference: it is here to set against the maps above, not to replace them.
        </p>
      </div>
      {!asked && (
        <div className="row gap-12 wrap">
          <button className="btn" onClick={() => setAsked(true)}>
            <ScanLine size={18} aria-hidden /> Run the baseline
          </button>
          <span className="change-prose">No model; a few seconds on the CPU.</span>
        </div>
      )}
      {b.loading && <Spinner label="Blending and differencing both dates…" />}
      <ErrorNote error={b.error} onRetry={b.reload} />
      {r && (
        <>
          <div className="stat-row" aria-label="What the baseline flags">
            <Stat
              label="Pixels flagged as changed"
              swatch={r.change_color}
              value={fmtPct(r.stats.changed_fraction, 1)}
              sub={`of ${r.stats.valid_pixels.toLocaleString('en-US')} pixels valid at both dates`}
            />
            <Stat label="Area flagged" value={`${fmtNum(r.stats.changed_area_km2, 3)} km²`} sub="10 m pixels" />
            <Stat
              label="Separate patches"
              value={r.stats.regions === null ? '–' : r.stats.regions.toLocaleString('en-US')}
              sub={r.stats.largest_region_pixels ? `largest ${fmtNum(r.stats.largest_region_pixels * 1e-4, 3)} km²` : undefined}
            />
            <Stat
              label="Direction (rule of thumb)"
              value={r.direction.label ?? '–'}
              sub={`threshold ${fmtNum(r.stats.threshold, 3)} (${r.stats.threshold_method ?? 'otsu'})`}
            />
          </div>
          <div className="grid cols-3">
            <figure className="change-figure">
              <img key={r.images.fused_1} className="base-img" src={r.images.fused_1} alt={`Radar and optical blend, ${fmtDate(r.settings.d1)}`} />
              <figcaption>Blend, {fmtDate(r.settings.d1)}</figcaption>
            </figure>
            <figure className="change-figure">
              <img key={r.images.fused_2} className="base-img" src={r.images.fused_2} alt={`Radar and optical blend, ${fmtDate(r.settings.d2)}`} />
              <figcaption>Blend, {fmtDate(r.settings.d2)}</figcaption>
            </figure>
            <figure className="change-figure">
              <div className="map-frame change-square">
                <SceneMap
                  bounds={aoi.bounds}
                  overlay={r.images.change}
                  opacity={0.95}
                  label={`Baseline change map of ${prettyAoi(aoi.aoi)} on satellite imagery`}
                />
              </div>
              <figcaption>
                <i className="swatch" style={{ background: r.change_color }} aria-hidden /> Flagged as changed, on satellite imagery. Grey
                veil: unchanged.
              </figcaption>
            </figure>
          </div>
          {r.direction.note && <p className="change-prose">{r.direction.note}</p>}
        </>
      )}
    </section>
  )
}

function Stat({ label, value, sub, swatch }: { label: string; value: string; sub?: string; swatch?: string }) {
  return (
    <div className="stat">
      <span className="label">
        {swatch && <i className="swatch" style={{ background: swatch }} aria-hidden />}
        {label}
      </span>
      <span className="value">{value}</span>
      {sub && <span className="xs muted">{sub}</span>}
    </div>
  )
}
