import { Download, Play, RotateCcw } from 'lucide-react'
import { Fragment, useEffect, useMemo, useRef, useState } from 'react'
import { CompositionBars, GroupedBars } from '../components/charts'
import { ImageTile } from '../components/ImageTile'
import { SiteHeader, SiteSelect } from '../components/SiteHeader'
import {
  Callout,
  Chip,
  Disclosure,
  DwCaveat,
  ErrorNote,
  FigTitle,
  LiveNote,
  Segmented,
  Slider,
  Spinner,
  Stepper,
  Takeaway,
} from '../components/ui'
import { checkpointName, fusionDefaultNote } from '../lib/checkpoints'
import { api, type CkptOption, type CompareResult, type MethodId, type MethodResult, type RealPair } from '../lib/api'
import { orderSeries, seriesColors } from '../lib/colors'
import { pickAoi, useAsync, useData } from '../lib/data'
import { bboxKm, fmtDate, fmtGap, fmtLat, fmtLon, fmtNum, fmtPct, fmtSeconds, prettyAoi } from '../lib/format'
import { BASE_LAYERS, layerChoices, methodLayer, parseMethodLayer, REAL_LAYERS, realLayerChoices } from '../lib/layers'
import type { Navigate } from '../lib/router'
import { useKeyedOut } from '../lib/keyout'
import { psnrClaim, rankByPsnr, rankMethods, shortMethod, takeawayClaim } from '../lib/takeaway'
import { useTheme } from '../lib/theme'
import { SwipeMap } from '../map/SwipeMap'

const METHOD_ORDER: MethodId[] = ['baseline', 'fusion', 'cloud_aware']
const METHOD_NOTE: Record<MethodId, string> = {
  baseline: 'Smooths the visible optical into the gap. No radar.',
  fusion: 'A trained network fills the gap from radar and the visible optical.',
  cloud_aware: 'No fill: the classifier sees the cloudy optical, the radar and the cloud mask.',
}
const DEFAULT_LEFT = 's2_rgb'
const DEFAULT_RIGHT = 's1_false'
const REAL_LEFT = 'real:cloudy'
const REAL_RIGHT = 'real:clear'
type CloudMode = 'synthetic' | 'real'
/** One-word layer names for the Fig. 1 switch and the layer strip; the full caption rides in the tooltip and alt text. */
const SHORT_LAYER: Record<string, string> = {
  s2_rgb: 'True colour',
  s2_nir: 'False colour',
  s1_false: 'Radar',
  dw_labels: 'Labels',
}

type Status = { status: 'idle' } | { status: 'running'; started: number } | { status: 'error'; error: Error }

export function Explorer({ params, navigate }: { params: Record<string, string>; navigate: Navigate }) {
  const { meta, aois } = useData()
  const theme = useTheme()
  const list = useMemo(() => aois.data?.aois ?? [], [aois.data])
  const aoi = pickAoi(list, params.aoi)
  const date = aoi && params.date && aoi.dates.includes(params.date) ? params.date : aoi?.dates[aoi.dates.length - 1]
  const m = meta.data
  // real cloudy scenes (data/real_clouds/): the URL asks for them with cloud=real&t=<cloudy date>
  const realList = useAsync((s) => api.realclouds(s), [])
  const realSites = realList.data?.pairs ?? {}
  const pairs: RealPair[] = (aoi && realSites[aoi.aoi]) || []
  const mode: CloudMode = params.cloud === 'real' && pairs.length > 0 ? 'real' : 'synthetic'
  const pair = mode === 'real' ? (pairs.find((p) => p.t === params.t) ?? pairs[pairs.length - 1]) : null

  const [rightId, setRightId] = useState(DEFAULT_RIGHT)
  const [opacity, setOpacity] = useState(0.95)
  const [cloud, setCloud] = useState(0.25)
  const [seed, setSeed] = useState(0)
  const [methods, setMethods] = useState<MethodId[]>(METHOD_ORDER)
  const [fusionCkpt, setFusionCkpt] = useState('default')
  const [clfCkpt, setClfCkpt] = useState('default')
  const [run, setRun] = useState<Status>({ status: 'idle' })
  const [last, setLast] = useState<CompareResult | null>(null)
  const [now, setNow] = useState(Date.now())
  const ac = useRef<AbortController | null>(null)

  useEffect(() => {
    if (m) setCloud(m.cloud.default)
  }, [m])

  // a new scene (or a switch between a synthetic and a real cloud) invalidates the last comparison and its layers
  useEffect(() => {
    ac.current?.abort()
    setRun({ status: 'idle' })
    setLast(null)
    setRightId((r) =>
      r.startsWith('cmp:') || r.startsWith('real:') !== (mode === 'real') ? (mode === 'real' ? REAL_RIGHT : DEFAULT_RIGHT) : r,
    )
  }, [aoi?.aoi, date, mode, pair?.t])

  useEffect(() => () => ac.current?.abort(), [])

  useEffect(() => {
    if (run.status !== 'running') return
    const t = setInterval(() => setNow(Date.now()), 250)
    return () => clearInterval(t)
  }, [run.status])

  const colors = useMemo(() => seriesColors(METHOD_ORDER, theme), [theme])
  const choices = useMemo(
    () => (aoi && pair ? realLayerChoices(aoi, pair.t, last, pair.labels !== false) : aoi && date ? layerChoices(aoi, date, last) : []),
    [aoi, date, last, pair],
  )
  const ranked = useMemo(() => (last ? rankMethods(last.methods) : []), [last])
  // a real cloud is scored against another date: rank the fills by closeness to it, the no-fill classifier last
  const rows = useMemo(() => {
    if (!last || last.mode !== 'real') return ranked
    return [...rankByPsnr(last.methods), ...ranked.filter((r) => r.psnr === null)]
  }, [last, ranked])

  if (aois.error)
    return (
      <div className="page explorer">
        <ErrorNote error={aois.error} onRetry={aois.reload} />
      </div>
    )
  if (!aoi || !date) {
    return (
      <div className="page explorer">
        {aois.loading ? (
          <Spinner label="Loading sites…" />
        ) : (
          <Callout tone="warn">No training or validation scenes were found in the data folder.</Callout>
        )}
      </div>
    )
  }

  const real = mode === 'real' && pair !== null
  const choice = (id: string) => choices.find((c) => c.id === id) ?? choices[0]
  const left = choice(last ? 'cmp:cloud' : real ? REAL_LEFT : DEFAULT_LEFT)
  const right = choice(rightId)
  const side = (c: typeof left) => ({
    url: c?.url ?? null,
    label: c ? (c.url ? c.label : `${c.label} (not available)`) : '',
  })
  const viewing = parseMethodLayer(right?.id ?? '')
  // the one selector for the right side: other layers of this date before a run, the methods after it
  const rightOptions = last
    ? METHOD_ORDER.filter((id) => last.methods.some((x) => x.method === id && x.status === 'ok')).map((id) => ({
        value: methodLayer(choices, id, 'fill') ?? `cmp:lc:${id}`,
        label: (
          <>
            <i className="swatch round" style={{ background: colors[id] }} aria-hidden />
            {shortMethod(id)}
          </>
        ),
      }))
    : real
      ? REAL_LAYERS.filter((l) => `real:${l.id}` !== REAL_LEFT).map((l) => ({
          value: `real:${l.id}`,
          label: l.label,
          disabled: !choices.find((c) => c.id === `real:${l.id}`)?.url,
        }))
      : BASE_LAYERS.filter((l) => l.id !== DEFAULT_LEFT).map((l) => ({
          value: l.id as string,
          label: SHORT_LAYER[l.id] ?? l.label,
          disabled: !choices.find((c) => c.id === l.id)?.url,
        }))

  const setMode = (next: CloudMode) =>
    navigate(
      'explorer',
      next === 'real' ? { aoi: aoi.aoi, date, cloud: 'real', t: pair?.t ?? pairs[pairs.length - 1]?.t } : { aoi: aoi.aoi, date },
      true,
    )

  const start = async () => {
    ac.current?.abort()
    const c = new AbortController()
    ac.current = c
    setRun({ status: 'running', started: Date.now() })
    try {
      const r = pair
        ? await api.realcompare({ aoi: aoi.aoi, t: pair.t, methods, fusion_ckpt: fusionCkpt, classifier_ckpt: clfCkpt }, c.signal)
        : await api.compare(
            {
              aoi: aoi.aoi,
              date,
              cloud,
              seed,
              methods,
              fusion_ckpt: fusionCkpt,
              classifier_ckpt: clfCkpt,
            },
            c.signal,
          )
      if (c.signal.aborted) return
      setLast(r)
      setRun({ status: 'idle' })
      // put the comparison on the map: the cloudy input against the best method's fill (or land cover)
      const best =
        (pair ? rankByPsnr(r.methods)[0]?.method : undefined) ??
        rankMethods(r.methods)[0]?.method ??
        r.methods.find((x) => x.status === 'ok')?.method
      const next = best ? methodLayer(pair ? realLayerChoices(aoi, pair.t, r, pair.labels !== false) : layerChoices(aoi, date, r), best, 'fill') : null
      if (next) setRightId(next)
    } catch (e) {
      if (!c.signal.aborted) setRun({ status: 'error', error: e as Error })
    }
  }

  const km = bboxKm(aoi.bounds)
  const claim = last?.mode === 'real' ? (psnrClaim(rankByPsnr(last.methods)) ?? takeawayClaim(ranked)) : takeawayClaim(ranked)
  const realSiteNames = Object.keys(realSites)
  const showsClasses = right?.id === 'dw_labels' || viewing?.product === 'lc'
  const threads = m?.threads ?? 2
  const running = run.status === 'running'

  return (
    <div className="page explorer">
      <SiteHeader
        aoi={aoi}
        sub={
          <span className="coords">
            {fmtLat(aoi.center?.[0], 3)} {fmtLon(aoi.center?.[1], 3)}
            {km && ` · ${km[0].toFixed(1)} × ${km[1].toFixed(1)} km`}
          </span>
        }
        site={
          <SiteSelect aois={list} value={aoi.aoi} withheld={m?.counts.test_withheld} onChange={(a) => navigate('explorer', { aoi: a })} />
        }
      >
        {real ? (
          <div className="field">
            <span className="field-label">Cloudy date</span>
            <Segmented
              label="Real cloudy acquisition"
              value={pair.t}
              onChange={(t) => navigate('explorer', { aoi: aoi.aoi, date, cloud: 'real', t }, true)}
              options={pairs.map((p) => ({ value: p.t, label: fmtDate(p.t) }))}
            />
          </div>
        ) : (
          <div className="field">
            <span className="field-label">Date</span>
            <Segmented
              label="Acquisition date"
              value={date}
              onChange={(d) => navigate('explorer', { aoi: aoi.aoi, date: d }, true)}
              options={aoi.dates.map((d) => ({ value: d, label: fmtDate(d) }))}
            />
          </div>
        )}
      </SiteHeader>
      {aoi.split === 'live' && <LiveNote scores={real ? 'real' : 'synthetic'} />}

      <div className="workbench">
        <section className="ex-fig" aria-labelledby="fig1">
          <FigTitle n={1} id="fig1">
            {last
              ? last.mode === 'real'
                ? `A real cloud on ${fmtDate(last.settings.date)}: ${fmtPct(last.scene.hidden_fraction)} of the scene under cloud or shadow`
                : `Same scene, ${fmtPct(last.scene.hidden_fraction)} hidden by a synthetic cloud`
              : real
                ? `${fmtDate(pair.t)}, a real cloud: drag the divider to compare it with the clear date`
                : `${fmtDate(date)}: drag the divider to compare two layers`}
          </FigTitle>
          <div className="ex-toolbar">
            <div className="ex-tool">
              <span className="ex-tool-label">Right side</span>
              <Segmented label="Right side of Fig. 1" value={right?.id ?? ''} onChange={setRightId} options={rightOptions} />
            </div>
            <label className="ex-tool">
              <span className="ex-tool-label">Overlay opacity</span>
              <input
                className="range ex-opacity"
                type="range"
                min={0}
                max={1}
                step={0.05}
                value={opacity}
                aria-label="Overlay opacity"
                onChange={(e) => setOpacity(Number(e.target.value))}
                style={{ ['--pct' as string]: `${opacity * 100}%` }}
              />
            </label>
          </div>
          <SwipeMap
            bounds={aoi.bounds}
            left={side(left)}
            right={side(right)}
            opacity={opacity}
            label={`Map of ${prettyAoi(aoi.aoi)}: left and right layers with a divider`}
          />
          <div className="ex-under">
            {showsClasses ? <ClassLegend /> : <span>Keyboard: focus the divider, then use the arrow keys.</span>}
          </div>

          <section className="ex-layers" aria-labelledby="ex-layers-title">
            <h3 id="ex-layers-title" className="ex-layers-title">
              {real ? <>Real cloud of {fmtDate(pair.t)}</> : <>Layers of {fmtDate(date)}</>} <span>· click one to show it on the right</span>
            </h3>
            <div className="ex-layer-row">
              {real && REAL_LAYERS.map((l) => {
                const id = `real:${l.id}`
                const c = choices.find((x) => x.id === id)
                return (
                  <div key={id} className="ex-layer" title={`${l.caption}. Click to show it on the right of Fig. 1.`}>
                    <ImageTile
                      src={c?.url}
                      alt={`${l.caption}, ${prettyAoi(aoi.aoi)}, ${pair.t}`}
                      caption={l.label}
                      onClick={() => setRightId(id)}
                      selected={right?.id === id}
                    />
                  </div>
                )
              })}
              {!real && BASE_LAYERS.map((l) => {
                const c = choices.find((x) => x.id === l.id)
                return (
                  <div key={l.id} className="ex-layer" title={`${l.caption}. Click to show it on the right of Fig. 1.`}>
                    <ImageTile
                      src={c?.url}
                      alt={`${l.caption}, ${prettyAoi(aoi.aoi)}, ${date}`}
                      caption={SHORT_LAYER[l.id] ?? l.label}
                      onClick={() => setRightId(l.id)}
                      selected={right?.id === l.id}
                    />
                  </div>
                )
              })}
            </div>
          </section>
        </section>

        <aside className="ex-side panel" aria-labelledby="cmp-title">
          <h2 id="cmp-title" className="title-s">
            {real ? 'Fill a real cloud and its shadow' : 'Cover this scene with a synthetic cloud'}
          </h2>
          <div className="field">
            <span className="field-label">Cloud</span>
            <Segmented
              label="Synthetic or real cloud"
              value={mode}
              onChange={(v) => setMode(v as CloudMode)}
              options={[
                { value: 'synthetic', label: 'Synthetic' },
                { value: 'real', label: 'Real', disabled: pairs.length === 0 },
              ]}
            />
            {pairs.length === 0 && realSiteNames.length > 0 && aoi.split !== 'live' && (
              <span className="ex-fine">
                Real cloudy scenes were exported for {realSiteNames.length} validation sites, not this one.{' '}
                <button
                  type="button"
                  className="btn link"
                  onClick={() => navigate('explorer', { aoi: realSiteNames[0], cloud: 'real' })}
                >
                  Open {prettyAoi(realSiteNames[0])}
                </button>
              </span>
            )}
          </div>
          {real ? (
            <RealPairFacts pair={pair} />
          ) : (
            <Slider
              label="Synthetic cloud cover"
              value={cloud}
              min={m?.cloud.min ?? 0.05}
              max={m?.cloud.max ?? 0.6}
              step={m?.cloud.step ?? 0.05}
              onChange={setCloud}
              format={(v) => fmtPct(v)}
            />
          )}
          <div className="field">
            <span className="field-label">Methods to run</span>
            <div className="row gap-8 wrap">
              {METHOD_ORDER.map((id) => (
                <Chip
                  key={id}
                  pressed={methods.includes(id)}
                  color={colors[id]}
                  onClick={() =>
                    setMethods((ms) =>
                      ms.includes(id) ? ms.filter((x) => x !== id) : METHOD_ORDER.filter((x) => x === id || ms.includes(x)),
                    )
                  }
                >
                  {shortMethod(id)}
                </Chip>
              ))}
            </div>
            {!methods.length && <span className="ex-warn">Pick at least one method to run.</span>}
          </div>
          {m && (
            <Checkpoints
              showSeed={!real}
              seed={seed}
              setSeed={setSeed}
              seedMax={m.seed_max}
              fusion={fusionCkpt}
              setFusion={setFusionCkpt}
              clf={clfCkpt}
              setClf={setClfCkpt}
            />
          )}
          <div className="ex-run">
            <button className="btn primary block" onClick={start} disabled={!methods.length || running}>
              {running ? (
                <span className="spinner" aria-hidden />
              ) : last ? (
                <RotateCcw size={18} aria-hidden />
              ) : (
                <Play size={18} aria-hidden />
              )}
              {running ? 'Running…' : last ? 'Run again' : 'Run comparison'}
            </button>
            {/* one status line that changes in place, so the column does not jump between idle, running and done */}
            <p className={`ex-status${last && !running ? '' : ' reserve'}`} role="status">
              {running ? (
                <>
                  <span className="num">{fmtSeconds((now - run.started) / 1000)}</span> on {threads} CPU threads. The first run loads the
                  models and can take about 30 s.
                </>
              ) : last ? (
                <>
                  {last.cached ? (
                    'From cache'
                  ) : (
                    <>
                      Computed in <span className="num">{fmtSeconds(last.elapsed)}</span>
                    </>
                  )}{' '}
                  · <span className="num">{fmtPct(last.scene.hidden_fraction)}</span> of valid pixels hidden
                </>
              ) : (
                <>Runs on {threads} CPU threads. The first run loads the models and can take about 30 s.</>
              )}
            </p>
            {run.status === 'error' && <ErrorNote error={run.error} onRetry={start} />}
          </div>
          {/* before a run, what it will compare; the takeaway and its scores take this place afterwards */}
          {!last && methods.length > 0 && (
            <div className="ex-result ex-before">
              <h3 className="ex-before-title">What this run compares</h3>
              <dl>
                {METHOD_ORDER.filter((id) => methods.includes(id)).map((id) => (
                  <div key={id}>
                    <dt>
                      <i className="swatch round" style={{ background: colors[id] }} aria-hidden />
                      {shortMethod(id)}
                    </dt>
                    <dd>{METHOD_NOTE[id].replace(/^No fill: t/, 'T')}</dd>
                  </div>
                ))}
              </dl>
              <p className="ex-fine">Scores appear here, and Figs. 2–4 and Table 1 under the map.</p>
            </div>
          )}
          {/* the takeaway stays mounted (it is a live region) and is shown once a run has scored something */}
          <div className={claim ? 'ex-result' : 'sr-only'}>
            <Takeaway claim={claim ?? ''} quiet={!claim}>
              {rows.length > 0 && (
                <div className="score-rows">
                  <span className="u">Method</span>
                  <span className="u" style={{ textAlign: 'right' }}>
                    mIoU, hidden
                  </span>
                  <span className="u">PSNR</span>
                  {rows.map((r) => (
                    <Fragment key={r.method}>
                      <span className="name">
                        <i className="swatch round" style={{ background: colors[r.method] }} aria-hidden />
                        {r.name}
                      </span>
                      <span className="v">{fmtNum(r.miou, 3)}</span>
                      <span className="u">{r.psnr === null ? 'no fill' : `${fmtNum(r.psnr, 2)} dB`}</span>
                    </Fragment>
                  ))}
                </div>
              )}
            </Takeaway>
          </div>
          {last && !running && (
            <a
              className="btn small ex-zip"
              href={`/api/web/compare/${last.key}/download.zip`}
              download
              title={
                last.geotiffs?.length
                  ? 'Images, scores and a README, plus GeoTIFFs on the input image\'s grid: each filled image, each land-cover map and the hidden-pixel mask'
                  : 'Images, scores and a README'
              }
            >
              <Download size={15} aria-hidden /> {last.geotiffs?.length ? 'Download: images, scores, GeoTIFFs (ZIP)' : 'Download this comparison (ZIP)'}
            </a>
          )}
        </aside>
      </div>

      <div className="ex-caveat">
        <DwCaveat scene real={real} />
      </div>

      {last && <CompareView result={last} colors={colors} />}
    </div>
  )
}

/** What the chosen real acquisition is: its date, how much the cloud and shadow hide, and the clear date it is scored against. */
function RealPairFacts({ pair }: { pair: RealPair }) {
  return (
    <div className="field">
      <dl className="kv ex-real">
        <dt>Cloudy date</dt>
        <dd>{fmtDate(pair.t)}</dd>
        <dt>Hidden</dt>
        <dd>
          {fmtPct(pair.hide)}{' '}
          <span className="muted">
            (cloud {fmtPct(pair.cloud)}, shadow {fmtPct(pair.shadow)}, and a margin around them)
          </span>
        </dd>
        <dt>Scored against</dt>
        <dd>
          {pair.t_ref ? fmtDate(pair.t_ref) : 'unknown'} <span className="muted">({fmtGap(pair.gap_days)}, clear)</span>
        </dd>
        {pair.labels === false && (
          <>
            <dt>Labels</dt>
            <dd className="muted">none for the clear date: land cover is not scored</dd>
          </>
        )}
      </dl>
      <span className="ex-fine">
        The clear date is another image: real change and haze between the two dates count against every method, so compare the
        methods with each other.
      </span>
    </div>
  )
}

function Checkpoints({
  showSeed = true,
  seed,
  setSeed,
  seedMax,
  fusion,
  setFusion,
  clf,
  setClf,
}: {
  showSeed?: boolean
  seed: number
  setSeed: (v: number) => void
  seedMax: number
  fusion: string
  setFusion: (v: string) => void
  clf: string
  setClf: (v: string) => void
}) {
  const { meta } = useData()
  const m = meta.data
  if (!m) return null
  return (
    <Disclosure summary={showSeed ? `Mask seed ${seed} and checkpoints` : 'Checkpoints'}>
      <div className="stack gap-12">
        {showSeed && <Stepper label="Mask seed (which cloud shape)" value={seed} min={0} max={seedMax} onChange={setSeed} />}
        {(['fusion', 'classifier'] as const).map((k) => {
          const g = m.checkpoints[k]
          const v = k === 'fusion' ? fusion : clf
          const set = k === 'fusion' ? setFusion : setClf
          const groups = groupCheckpoints(g.options)
          const def = g.options.find((o) => o.path === g.default)
          const path = v === 'default' ? g.default : v
          return (
            <label key={k} className="field">
              <span className="field-label">
                <span>{k === 'fusion' ? 'Fusion checkpoint' : 'Classifier checkpoint'}</span>
                <span className="mono xs muted">{g.env_var}</span>
              </span>
              <select className="select" value={v} onChange={(e) => set(e.target.value)}>
                <option value="default">Default · {def?.label ?? g.default?.split('/').pop() ?? 'none found'}</option>
                {groups.map(([group, opts]) => (
                  <optgroup key={group} label={group}>
                    {opts.map((o) => (
                      <option key={o.path} value={o.path} title={o.path}>
                        {o.label ?? o.path} {o.status !== 'found' ? `(${o.status})` : ''}
                      </option>
                    ))}
                  </optgroup>
                ))}
              </select>
              {path && <span className="mono xs muted ex-ckpt-path">{path}</span>}
            </label>
          )
        })}
        <p className="ex-fine">
          {fusionDefaultNote(m.checkpoints.fusion)} The others are earlier or alternative runs from the run log, kept for comparison; only
          files found on this machine are offered.
        </p>
      </div>
    </Disclosure>
  )
}

/** Options in their discovery order, grouped by the API's plain group name (first appearance decides the order). */
function groupCheckpoints(options: CkptOption[]): [string, CkptOption[]][] {
  const out = new Map<string, CkptOption[]>()
  for (const o of options) {
    const g = o.group ?? 'Checkpoints'
    if (!out.has(g)) out.set(g, [])
    out.get(g)!.push(o)
  }
  return [...out.entries()]
}

function ClassLegend({ checker = 'Checkerboard: no data or no confident label' }: { checker?: string }) {
  const { meta } = useData()
  if (!meta.data) return null
  return (
    <div className="legend" aria-label="Land-cover classes">
      {meta.data.classes.map((c) => (
        <span key={c.name}>
          <i className="swatch" style={{ background: c.color }} aria-hidden />
          {c.name}
        </span>
      ))}
      <span>{checker}</span>
    </div>
  )
}

/** Figures 2–4 and Table 1. Fig. 2 is a matrix: one column per method (the reference first), one row per product, so
 *  each fill sits level with the true optical, each land cover with the labels, each agreement map with the cloud. */
function CompareView({ result, colors }: { result: CompareResult; colors: Record<string, string> }) {
  const { meta } = useData()
  const classes = meta.data?.classes ?? []
  const ok = result.methods.filter((x) => x.status === 'ok')
  const notOk = result.methods.filter((x) => x.status !== 'ok')
  const notes = ok.filter((x) => x.message)
  const scored = orderSeries(
    ok.filter((x) => x.scores.iou_hidden),
    (x) => x.method,
  )
  const best = rankMethods(result.methods)[0]?.method
  const real = result.mode === 'real' ? result.real : undefined
  return (
    <div className="ex-results">
      {notOk.length + notes.length > 0 && (
        <div className="ex-notices">
          {notOk.map((x) => (
            <div key={x.method} className="notice" role="status">
              <b>{shortMethod(x.method)}</b> is {x.status}: {x.message}
            </div>
          ))}
          {notes.map((x) => (
            <div key={x.method} className="notice">
              <b>{shortMethod(x.method)}:</b> {x.message}
            </div>
          ))}
        </div>
      )}

      <section className="ex-block" aria-labelledby="fig2">
        <FigTitle n={2} id="fig2">
          Each method, side by side
        </FigTitle>
        <div className="ex-methods" style={{ ['--cols' as string]: ok.length + 1 }}>
          <div className="ex-method">
            <div className="method-head">
              <i className="swatch round" style={{ background: 'var(--ink-3)' }} aria-hidden />
              <span className="title-s">Reference</span>
            </div>
            <p className="method-note">
              {real
                ? 'For checking: the nearest clear date and its labels, never shown to the methods, and the real cloudy input.'
                : 'For checking: the true optical and the labels, never shown to the methods, and the cloudy input.'}
            </p>
            {real ? (
              <ImageTile
                src={result.reference.true_optical}
                alt={`Clear reference of ${real.t_ref ?? 'another date'}`}
                caption={`Clear reference, ${real.t_ref ? fmtDate(real.t_ref) : 'date unknown'} (${fmtGap(real.gap_days)})`}
              />
            ) : (
              <ImageTile src={result.reference.true_optical} alt="True cloud-free optical" caption="True cloud‑free optical" />
            )}
            {result.reference.labels ? (
              <ImageTile
                src={result.reference.labels}
                alt="Dynamic World labels"
                caption={real?.t_ref ? `Dynamic World labels, ${fmtDate(real.t_ref)}` : 'Dynamic World labels'}
              />
            ) : real ? (
              <p className="method-note">No Dynamic World labels were exported for this clear date, so land cover is not scored.</p>
            ) : (
              <div aria-hidden />
            )}
            <ImageTile
              src={result.reference.input_cloudy}
              alt={real ? 'Input optical with the real cloud' : 'Input optical with the synthetic cloud'}
              caption={
                real
                  ? `Input: real cloud, ${fmtPct(result.scene.hidden_fraction)} hidden`
                  : `Input: ${fmtPct(result.scene.hidden_fraction)} hidden by the cloud`
              }
            />
            {real ? (
              <ImageTile
                src={result.reference.cloud_mask}
                alt="Real cloud mask: cloud white, shadow grey, the margin around them dark grey"
                caption={`Hidden: cloud ${fmtPct(real.cloud_share_hidden)}, shadow ${fmtPct(real.shadow_share_hidden)}${
                  real.margin_share_hidden ? `, margin ${fmtPct(real.margin_share_hidden)}` : ''
                }`}
              />
            ) : (
              <div aria-hidden />
            )}
          </div>
          {ok.map((x) => (
            <MethodCard key={x.method} r={x} color={colors[x.method]} cloudy={result.reference.input_cloudy} />
          ))}
        </div>
        <div className="ex-key">
          <ClassLegend checker="Checkerboard: no data or no confident label; in an agreement map, outside the cloud (not scored)" />
          <p>Agreement maps: green agrees with Dynamic World, red disagrees. Filled optical: the cloud is outlined in white.</p>
        </div>
      </section>

      <section className="ex-block" aria-labelledby="tab1">
        <h2 id="tab1" className="fig-title">
          <span className="fig-no">Table 1</span>Scores on the hidden pixels of this scene
        </h2>
        <div className="panel ex-table">
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Method</th>
                  <th>Classifier</th>
                  <th className="num">PSNR (dB)</th>
                  <th className="num">RMSE</th>
                  <th className="num">mIoU, hidden</th>
                  <th className="num">Agreement, hidden</th>
                  <th className="num">mIoU, whole scene</th>
                  <th className="num">Time</th>
                </tr>
              </thead>
              <tbody>
                {result.methods.map((x) => (
                  <tr key={x.method} className={x.method === best ? 'best' : undefined}>
                    <td>
                      <span className="row gap-8">
                        <i className="swatch round" style={{ background: colors[x.method] }} aria-hidden />
                        <b>{shortMethod(x.method)}</b>
                        {x.method === best && <span className="sr-only">(best agreement)</span>}
                      </span>
                    </td>
                    <td className="muted">{x.status === 'ok' ? x.classifier : x.status}</td>
                    <td className="num">{x.scores.psnr_hidden === null ? 'no fill' : fmtNum(x.scores.psnr_hidden, 2)}</td>
                    <td className="num">{fmtNum(x.scores.rmse_hidden, 4)}</td>
                    <td className="num">{fmtNum(x.scores.miou_hidden, 3)}</td>
                    <td className="num">{fmtPct(x.scores.agree_hidden, 1)}</td>
                    <td className="num">{fmtNum(x.scores.miou_whole, 3)}</td>
                    <td className="num">{fmtSeconds(x.seconds)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        {real ? (
          <p className="ex-note">
            PSNR and RMSE compare a fill with the clear reference of {real.t_ref ? fmtDate(real.t_ref) : 'another date'} (
            {fmtGap(real.gap_days)}; data range 0.5), so change between the two dates counts as error for every method.
            {real.visible_floor_psnr !== null && (
              <>
                {' '}
                For scale: where the cloud left the scene visible, the cloudy date itself scores{' '}
                <span className="num">{fmtNum(real.visible_floor_psnr, 2)} dB</span> against it.
              </>
            )}{' '}
            mIoU and agreement compare land cover with Dynamic World of the clear date. The highlighted row agrees best.
          </p>
        ) : (
          <p className="ex-note">
            PSNR and RMSE compare a fill with the true optical (data range 0.5). mIoU and agreement compare land cover with Dynamic World.
            The highlighted row agrees best.
          </p>
        )}
        <p className="ex-note">
          {result.settings.fusion_ckpt && (
            <>
              Fill model: {checkpointName(meta.data?.checkpoints.fusion, result.settings.fusion_ckpt, 'fusion')}.{' '}
            </>
          )}
          Classifier: {checkpointName(meta.data?.checkpoints.classifier, result.settings.classifier_ckpt, 'classifier')}.
        </p>
        {result.disclaimer && (
          <Disclosure summary="About this comparison">
            <p className="ex-note">{result.disclaimer}</p>
          </Disclosure>
        )}
      </section>

      {scored.length > 0 && classes.length > 0 && (
        <Disclosure
          summary={
            <span className="fig-title small">
              <span className="fig-no">Fig. 3–4</span>Per‑class detail
            </span>
          }
        >
          <div className="ex-perclass">
            <section className="ex-block" aria-labelledby="fig3">
              <FigTitle n={3} id="fig3" small>
                Per‑class agreement (IoU) with Dynamic World, hidden pixels
              </FigTitle>
              <GroupedBars
                ariaLabel="Per-class IoU by method on the hidden pixels"
                categories={classes.map((c) => c.name)}
                series={scored.map((x) => ({
                  name: shortMethod(x.method),
                  color: colors[x.method],
                  values: x.scores.iou_hidden ?? [],
                }))}
              />
              <p className="ex-note">A class absent from the hidden pixels has no bar.</p>
            </section>
            <section className="ex-block" aria-labelledby="fig4">
              <FigTitle n={4} id="fig4" small>
                Class mix under the cloud
              </FigTitle>
              <CompositionBars
                ariaLabel="Class fractions on the hidden pixels"
                classes={classes}
                rows={[
                  ...(result.label_fractions_hidden
                    ? [
                        {
                          name: 'Dynamic World',
                          values: result.label_fractions_hidden,
                        },
                      ]
                    : []),
                  ...scored.map((x) => ({
                    name: shortMethod(x.method),
                    values: x.scores.fractions_hidden,
                  })),
                ]}
              />
            </section>
          </div>
        </Disclosure>
      )}
    </div>
  )
}

/** One column of Fig. 2. Always six slots (head, note, three images, scores) so the rows line up across methods. */
function MethodCard({ r, color, cloudy }: { r: MethodResult; color: string; cloudy: string }) {
  const agreement = useKeyedOut(r.images.agreement)
  const name = shortMethod(r.method)
  return (
    <div className="ex-method">
      <div className="method-head">
        <i className="swatch round" style={{ background: color }} aria-hidden />
        <span className="title-s">{name}</span>
      </div>
      <p className="method-note">{METHOD_NOTE[r.method]}</p>
      {r.images.filled ? (
        <ImageTile src={r.images.filled} alt={`${name}: gap-filled optical, cloud outlined in white`} caption="Gap‑filled optical" />
      ) : (
        <ImageTile src={cloudy} alt="Cloudy optical seen by the classifier" caption="Not filled: sees the cloudy input" />
      )}
      {r.images.landcover ? (
        <ImageTile src={r.images.landcover} alt={`${name}: land cover`} caption={`Land cover (${r.classifier} classifier)`} />
      ) : (
        <div aria-hidden />
      )}
      {agreement ? (
        <ImageTile
          src={agreement}
          alt={`${name}: agreement with Dynamic World on the hidden pixels; green agrees, red disagrees`}
          caption="Agreement with Dynamic World"
        />
      ) : (
        <div aria-hidden />
      )}
      <dl className="kv">
        <dt>mIoU, hidden</dt>
        <dd>{fmtNum(r.scores.miou_hidden, 3)}</dd>
        <dt>PSNR</dt>
        <dd>{r.scores.psnr_hidden === null ? 'no fill' : `${fmtNum(r.scores.psnr_hidden, 2)} dB`}</dd>
      </dl>
    </div>
  )
}
