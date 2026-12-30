import { Download } from 'lucide-react'
import { useCallback, useMemo, useState } from 'react'
import { BeforeAfter, Facts, TransitionMatrix } from '../components/charts'
import { Thumbs, type Thumb } from '../components/Print'
import { SiteHeader, SiteSelect } from '../components/SiteHeader'
import { ClassLegend, Empty, ErrorNote, LinkList, LiveNote, Segmented, Spinner, TableWrap, Takeaway } from '../components/ui'
import { api, layerUrl, type Aoi, type ChangeResult, type ChangeType } from '../lib/api'
import { changeSource, pickChangeAoi, useAsync, useData } from '../lib/data'
import { fmtDate, fmtInt, fmtKm2, fmtNum, fmtPct, fmtPp, isNum, prettyAoi } from '../lib/format'
import type { Navigate } from '../lib/router'
import { seasonNote } from '../lib/season'
import { changeSpot } from '../lib/spot'
import { storyOf, type SiteStory } from '../lib/stories'
import { SwipeMap } from '../map/SwipeMap'

const TYPES: ChangeType[] = ['urban_gain', 'forest_loss', 'water_change']
type View = 'change' | 'lc' | 'rgb' | 'radar'

export function Change({ params, navigate }: { params: Record<string, string>; navigate: Navigate }) {
  const { meta, aois, results } = useData()
  const list = useMemo(() => (aois.data?.aois ?? []).filter((a) => a.dates.length >= 2), [aois.data])
  const files = results.data?.stories ?? []
  const storyAois = useMemo(() => files.flatMap((f) => f.stories.map((s) => s.aoi)), [files])
  // without an explicit site, wait for the change stories so the page opens on a site where something changed
  const waiting = !params.aoi && results.loading
  const aoi = waiting ? undefined : pickChangeAoi(list, storyAois, params.aoi)
  const dates = aoi?.dates ?? []
  const d1 = params.d1 && dates.slice(0, -1).includes(params.d1) ? params.d1 : dates[0]
  const d2 = params.d2 && params.d2 > (d1 ?? '') && dates.includes(params.d2) ? params.d2 : dates[dates.length - 1]
  const { labelled, source } = changeSource(aoi, [d1, d2], params.source)
  const ask = `${aoi?.aoi}|${d1}|${d2}|${source}`
  const [view, setView] = useState<View>('change')

  const set = useCallback(
    (p: Record<string, string | undefined>) => navigate('change', { aoi: aoi?.aoi, d1, d2, source, ...p }, true),
    [navigate, aoi?.aoi, d1, d2, source],
  )

  const go = !!aoi && !!d1 && !!d2
  const change = useAsync(go ? (s) => api.change({ aoi: aoi!.aoi, d1: d1!, d2: d2!, source }, s) : null, [ask, go], `change|${ask}`)

  if (aois.error || !aoi || !d1 || !d2)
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

  // while the next answer is on its way the last one stays, dimmed, but never another site's
  const r = change.data?.settings.aoi === aoi.aoi ? change.data : null
  const place = prettyAoi(aoi.aoi)
  const classes = meta.data?.classes ?? []
  const story = storyOf(files, aoi.aoi, meta.data?.checkpoints.classifier.default)
  const shown: View = r || change.loading ? view : view === 'radar' ? 'radar' : 'rgb'
  const layer = (d: string, l: 's2_rgb' | 's1_false') => layerUrl(aoi.aoi, d, l)
  const views: Record<View, { label: string; left: string | null; right: string | null; pixels?: boolean; under?: string }> = {
    change: { label: 'What changed', left: r?.images.change ?? null, right: null, pixels: true, under: layer(d2, 's2_rgb') },
    lc: { label: 'Land cover', left: r?.images.t1 ?? null, right: r?.images.t2 ?? null, pixels: true },
    rgb: { label: 'True colour', left: layer(d1, 's2_rgb'), right: layer(d2, 's2_rgb') },
    radar: { label: 'Radar', left: layer(d1, 's1_false'), right: layer(d2, 's1_false') },
  }
  const v = views[shown]
  const thumbs: Thumb[] = (Object.keys(views) as View[]).map((id) => ({ id, label: views[id].label, src: views[id].left, pair: views[id].right, pixels: views[id].pixels, under: views[id].under }))

  return (
    <div className="page operate">
      <SiteHeader
        aoi={aoi}
        site={
          <SiteSelect aois={list} value={aoi.aoi} withheld={meta.data?.counts.test_withheld} onChange={(a) => navigate('change', { aoi: a, source }, true)} />
        }
        note={aoi.split === 'live' ? <LiveNote /> : undefined}
      />

      <div className="bench">
        <div className="bench-main">
          <div className="viewer">
            <SwipeMap
              bounds={aoi.bounds}
              scene={aoi.aoi}
              left={{ url: v.left, label: v.right ? fmtDate(d1) : `${v.label}, over the satellite image`, pixels: v.pixels }}
              under={v.under ? { url: v.under, label: `Satellite image, ${fmtDate(d2)}` } : null}
              right={v.right ? { url: v.right, label: fmtDate(d2), pixels: v.pixels } : null}
              spot={r ? changeSpot(r, classes) : undefined}
              label={`Map of ${place}`}
              strip={
                <>
                  <b>{place}</b>
                  {fmtDate(d1)} to {fmtDate(d2)}
                </>
              }
              legend={
                shown === 'change' && r ? (
                  <ul className="legend" aria-label="Kinds of change">
                    {r.change_legend.map((c) => (
                      <li key={c.type}>
                        <i className="swatch" style={{ background: c.color }} aria-hidden />
                        {c.label}
                      </li>
                    ))}
                  </ul>
                ) : shown === 'lc' && r ? (
                  <ClassLegend classes={classes} />
                ) : undefined
              }
            />
            <Thumbs items={thumbs} value={shown} onChange={(id) => setView(id as View)} label="Picture on show" />
          </div>
        </div>

        <section className="bench-side" aria-labelledby="change-title">
          <h2 id="change-title">What changed between two dates</h2>
          <div className="field-pair">
            <label className="field">
              <span className="field-label">From</span>
              <select className="select" value={d1} onChange={(e) => set({ d1: e.target.value, d2: d2 > e.target.value ? d2 : undefined })}>
                {dates.slice(0, -1).map((d) => (
                  <option key={d} value={d}>
                    {fmtDate(d)}
                  </option>
                ))}
              </select>
            </label>
            <label className="field">
              <span className="field-label">To</span>
              <select className="select" value={d2} onChange={(e) => set({ d2: e.target.value })}>
                {dates
                  .filter((d) => d > d1)
                  .map((d) => (
                    <option key={d} value={d}>
                      {fmtDate(d)}
                    </option>
                  ))}
              </select>
            </label>
          </div>
          <div className="field">
            <span className="field-label">Land‑cover maps from</span>
            <Segmented
              fill
              label="Land-cover maps from"
              value={source}
              onChange={(s) => set({ source: s })}
              options={[
                { value: 'dw', label: 'Dynamic World', disabled: !labelled },
                { value: 'classifier', label: 'Our classifier' },
              ]}
            />
            {!labelled && <p className="field-hint">These dates have no Dynamic World labels here.</p>}
          </div>
          {change.error ? (
            <ErrorNote error={change.error} onRetry={change.reload} />
          ) : r ? (
            <Answer
              r={r}
              busy={change.loading}
              others={list.filter((a) => storyAois.includes(a.aoi) && a.aoi !== aoi.aoi)}
              open={(a) => navigate('change', { aoi: a, source }, true)}
              weigh={() => navigate('provenance', { aoi: aoi.aoi, dates: `${d1},${d2}` })}
            />
          ) : (
            <div className="answer-wait">
              <Spinner label={source === 'dw' ? 'Comparing the two maps' : 'Classifying both dates. This takes a few seconds.'} />
            </div>
          )}
        </section>
      </div>

      {r && r.changed_fraction >= 0.0005 && <ClassChange r={r} colors={classes.map((c) => c.color)} busy={change.loading} />}
      {story && <Story story={story} r={r} />}
      {r?.agreement && <Agreement r={r} />}
      <PixelDifference key={`${aoi.aoi}|${d1}|${d2}`} aoi={aoi} d1={d1} d2={d2} change={r?.images.change ?? null} />
    </div>
  )
}

/** The answer in one sentence, then how much of it is of each kind. */
export function Answer({ r, busy, others, open, weigh }: { r: ChangeResult; busy: boolean; others: Aoi[]; open: (aoi: string) => void; weigh: () => void }) {
  const dw = r.settings.source === 'dw'
  const ground = dw ? 'labelled ground' : 'scene'
  const area = (share: number) => (!isNum(r.area_km2) ? '—' : share === 0 ? '0 km²' : fmtKm2(share * r.area_km2))
  const part = (share: number) => (share === 0 ? '0%' : share < 0.0005 ? '<0.1%' : fmtPct(share, 1))
  const none = r.changed_fraction < 0.0005
  const top = r.top_changes[0]
  const season = none ? null : seasonNote([r.settings.d1, r.settings.d2])
  const twice = Object.values(r.by_type).reduce((a, b) => a + b, 0) - r.changed_fraction
  return (
    <div className={`answer${busy ? ' stale' : ''}`} aria-busy={busy}>
      <Takeaway
        label="Result"
        claim={none ? `Nothing changed class here between these dates.` : `${fmtPct(r.changed_fraction, 1)} of the ${ground} changed class${top ? `, mostly ${top.from.toLowerCase()} to ${top.to.toLowerCase()}` : ''}.`}
      />
      {none ? (
        others.length > 0 && (
          <p className="field-hint">
            Sites with a known change:{' '}
            <LinkList items={others.map((a) => ({ key: a.aoi, label: prettyAoi(a.aoi), onClick: () => open(a.aoi) }))} />
          </p>
        )
      ) : (
        <table className="tally">
          <thead>
            <tr>
              <th scope="col">Kind of change</th>
              <th scope="col">Share</th>
              <th scope="col">Area</th>
            </tr>
          </thead>
          <tbody>
            {([...TYPES, 'other'] as const).map((t) => {
              const c = r.change_legend.find((x) => x.type === t)
              return (
                <tr key={t}>
                  <th scope="row">
                    <span className="series">
                      <i className="swatch" style={{ background: c?.color }} aria-hidden />
                      {c?.label ?? t}
                    </span>
                  </th>
                  <td>{part(r.by_type[t])}</td>
                  <td>{area(r.by_type[t])}</td>
                </tr>
              )
            })}
            <tr className="sum">
              <th scope="row">Any change of class</th>
              <td>{part(r.changed_fraction)}</td>
              <td>{area(r.changed_fraction)}</td>
            </tr>
          </tbody>
        </table>
      )}
      {!none && twice >= 0.0005 && (
        <p className="field-hint">Ground can be of two kinds at once, as where forest became urban. So the kinds add up to more than the total.</p>
      )}
      <p className="field-hint">
        {dw
          ? 'Dynamic World’s labels come from a pretrained model and flicker from date to date. They are weak labels, not ground truth.'
          : `These are the classifier’s maps, not ground truth.${r.agreement ? ' Their agreement with Dynamic World’s change is below.' : ''}`}
        {isNum(r.area_km2) && ` Only the ${fmtKm2(r.area_km2)} ${dw ? 'labelled' : 'with data'} on both dates counts.`}
      </p>
      {season && <p className="field-hint">{season}</p>}
      {!none && (
        <p className="field-hint">
          Two maps also differ where neither is sure.{' '}
          <button type="button" className="link" onClick={weigh}>
            See how likely each change is
          </button>
        </p>
      )}
      <div>
        <a className="btn small" href={`/api/web/change/${r.key}/download.zip`} download>
          <Download size={16} strokeWidth={2.2} aria-hidden />
          {r.geotiffs?.length ? 'Download maps, tables and GeoTIFFs' : 'Download maps and tables'}
        </a>
      </div>
    </div>
  )
}

function ClassChange({ r, colors, busy }: { r: ChangeResult; colors: string[]; busy: boolean }) {
  const from = fmtDate(r.settings.d1)
  const to = fmtDate(r.settings.d2)
  return (
    <section className={`section ruled${busy ? ' stale' : ''}`} aria-labelledby="classes-title">
      <h2 id="classes-title" className="sr-only">
        Class by class
      </h2>
      <div className="change-classes">
        <div>
          <h3>How much of each class there was</h3>
          <BeforeAfter
            from={from}
            to={to}
            ariaLabel={`Share of each class on ${from} and on ${to}`}
            rows={r.classes.map((name, i) => ({ name, color: colors[i], before: r.fractions.t1[i], after: r.fractions.t2[i] }))}
          />
        </div>
        <div>
          <h3>
            What each class of {from} had become by {to}
          </h3>
          <TransitionMatrix classes={r.classes} matrix={r.transitions} colors={colors} from={from} to={to} />
        </div>
      </div>
    </section>
  )
}

/** A site where a known change should show: what was expected, and what the classifier and Dynamic World made of it. */
function Story({ story: s, r }: { story: SiteStory; r: ChangeResult | null }) {
  // each side of the check counts a date's own labelled pixels; the figures above count pixels labelled on both dates
  const i = r && r.settings.source === 'dw' ? r.classes.indexOf(s.class ?? '') : -1
  const a = i >= 0 ? r!.fractions.t1[i] : null
  const b = i >= 0 ? r!.fractions.t2[i] : null
  const both = isNum(a) && isNum(b) && r!.settings.d1 === s.first && r!.settings.d2 === s.last ? b - a : null
  const care = both !== null && isNum(s.dw_delta) && Math.abs(s.dw_delta - both) > 0.05
  return (
    <section className="section ruled" aria-labelledby="story-title">
      <div className="section-head">
        <div>
          <h2 id="story-title">A change we expected here</h2>
        </div>
      </div>
      <div className="story">
        <div className="stack gap-12">
          <p className="claim">
            {s.class ?? 'The tracked class'} {s.expected_sign === 1 ? 'should grow' : s.expected_sign === -1 ? 'should shrink' : 'is followed'} between{' '}
            {s.first ? fmtDate(s.first) : 'the first date'} and {s.last ? fmtDate(s.last) : 'the last date'}. The classifier{' '}
            {s.pass ? 'gets the direction right' : 'gets the direction wrong'}.
          </p>
          <p>
            {s.right} of {s.runs} saved classifier runs get it right.{' '}
            {s.held_out ? 'The run shown here never saw this site.' : 'The run shown here was trained on this site, so it is no test of that run.'}
          </p>
          {care && (
            <p>
              <b>Read Dynamic World’s number with care.</b> It counts each date’s own labelled pixels, and far more of this site is
              labelled on one date than on the other. On the pixels labelled both times the change is only {fmtPp(both)}.
            </p>
          )}
        </div>
        <Facts
          rows={[
            [`${s.class ?? 'Class'} share, our classifier`, fmtPp(s.clf_delta)],
            [`${s.class ?? 'Class'} share, Dynamic World`, fmtPp(s.dw_delta)],
          ]}
        />
      </div>
    </section>
  )
}

/** The classifier's change scored against Dynamic World's. */
function Agreement({ r }: { r: ChangeResult }) {
  return (
    <section className="section ruled" aria-labelledby="agree-title">
      <div className="section-head">
        <div>
          <h2 id="agree-title">Our classifier against Dynamic World</h2>
          <p>Agreement, not accuracy: Dynamic World’s change includes its own flicker, so a perfect match is not the aim.</p>
        </div>
      </div>
      <TableWrap label="Agreement with Dynamic World, by kind of change">
        <table className="table">
          <thead>
            <tr>
              <th>Kind of change</th>
              <th className="num">Precision</th>
              <th className="num">Recall</th>
              <th className="num">F1</th>
              <th className="num">Our share</th>
              <th className="num">Dynamic World’s share</th>
              <th className="num">Area ratio</th>
            </tr>
          </thead>
          <tbody>
            {TYPES.map((t) => {
              const a = r.agreement![t]
              return (
                <tr key={t}>
                  <th scope="row">{r.change_legend.find((x) => x.type === t)?.label ?? t}</th>
                  <td className="num">{fmtNum(a.precision, 2)}</td>
                  <td className="num">{fmtNum(a.recall, 2)}</td>
                  <td className="num">{fmtNum(a.f1, 2)}</td>
                  <td className="num">{fmtPct(r.by_type[t], 1)}</td>
                  <td className="num">{fmtPct(a.dw_fraction, 1)}</td>
                  <td className="num">{fmtNum(a.area_ratio, 2)}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </TableWrap>
    </section>
  )
}

/** The simplest way to look for change: blend radar and optical on each date, subtract, and split at Otsu's threshold.
 *  Shown in the same frame as the class change, so the two can be flipped between. */
function PixelDifference({ aoi, d1, d2, change }: { aoi: Aoi; d1: string; d2: string; change: string | null }) {
  const [asked, setAsked] = useState(false)
  const [view, setView] = useState('flagged')
  const b = useAsync(asked ? (s) => api.baseline({ aoi: aoi.aoi, d1, d2 }, s) : null, [asked], `baseline|${aoi.aoi}|${d1}|${d2}`)
  const r = b.data
  const shown = view === 'classes' && !change ? 'flagged' : view
  return (
    <section className={`section ruled${r ? '' : ' off-paper'}`} aria-labelledby="pixel-title">
      <div className="section-head">
        <div>
          <h2 id="pixel-title">Against a plain pixel difference</h2>
          <p>
            The simplest method blends radar and optical on each date, subtracts the two, and splits the result at Otsu’s threshold. It
            flags any change in brightness, such as season, moisture or haze, so it shows what the land‑cover maps leave out. It was
            never checked against a reference.
          </p>
        </div>
      </div>
      {b.error && <ErrorNote error={b.error} onRetry={b.reload} />}
      {!r && !b.error && (
        <button type="button" className="btn" onClick={() => setAsked(true)} disabled={asked} aria-busy={asked}>
          {asked && <span className="spinner" aria-hidden />}
          {asked ? 'Subtracting the two dates' : 'Run the pixel difference'}
        </button>
      )}
      {r && (
        <div className="bench">
          <div className="viewer">
            <SwipeMap
              bounds={aoi.bounds}
              scene={aoi.aoi}
              left={
                shown === 'blends'
                  ? { url: r.images.fused_1, label: fmtDate(d1) }
                  : { url: shown === 'classes' ? change : r.images.change, label: shown === 'classes' ? 'Class change' : 'Flagged pixels', pixels: true }
              }
              right={shown === 'blends' ? { url: r.images.fused_2, label: fmtDate(d2) } : null}
              label={`Pixel difference of ${prettyAoi(aoi.aoi)}`}
              strip={
                <>
                  <b>{prettyAoi(aoi.aoi)}</b>
                  {shown === 'classes' ? 'pixels that changed class' : shown === 'blends' ? 'radar and optical, blended' : 'pixels flagged as changed'}
                </>
              }
              legend={
                shown === 'flagged' ? (
                  <ul className="legend">
                    <li>
                      <i className="swatch" style={{ background: r.change_color }} aria-hidden />
                      Flagged as changed
                    </li>
                  </ul>
                ) : undefined
              }
            />
            <Thumbs
              label="Picture on show"
              value={shown}
              onChange={setView}
              items={[
                { id: 'flagged', label: 'Flagged', src: r.images.change, pixels: true },
                { id: 'classes', label: 'Class change', src: change, pixels: true, title: 'The change of class from the maps above, in the same frame' },
                { id: 'blends', label: 'The blends', src: r.images.fused_1, pair: r.images.fused_2 },
              ]}
            />
          </div>
          <div className="stack gap-16">
            <p className="claim">It flags {fmtPct(r.stats.changed_fraction, 1)} of the scene as changed.</p>
            <Facts
              rows={[
                ['Area flagged', isNum(r.stats.changed_area_km2) ? fmtKm2(r.stats.changed_area_km2) : '—'],
                ['Separate patches', fmtInt(r.stats.regions)],
                ['Largest patch', isNum(r.stats.largest_region_pixels) ? fmtKm2(r.stats.largest_region_pixels * 1e-4) : '—'],
                ['Otsu’s threshold', fmtNum(r.stats.threshold, 3)],
                ['Direction, by rule of thumb', r.direction.label?.toLowerCase() ?? '—'],
              ]}
            />
          </div>
        </div>
      )}
    </section>
  )
}
