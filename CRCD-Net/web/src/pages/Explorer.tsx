import { useEffect, useMemo, useRef, useState } from 'react'
import { Thumbs } from '../components/Print'
import { SiteHeader, SiteSelect } from '../components/SiteHeader'
import { ClassLegend, Empty, ErrorNote, errorText, LiveNote, Segmented, Slider, Spinner, Stepper, Takeaway } from '../components/ui'
import { api, type CompareResult, type MethodId, type RealPair } from '../lib/api'
import { seriesColors } from '../lib/colors'
import { pickAoi, useAsync, useData } from '../lib/data'
import { fmtDate, fmtPct, fmtSeconds, prettyAoi, uncapital } from '../lib/format'
import { useKeyedOut } from '../lib/keyout'
import { besideOf, firstLayer, isLabelMap, layerChoices, leftGroups, methodLayer, parseMethodLayer, realLayerChoices, shortName, smallPrints, type LayerChoice } from '../lib/layers'
import type { Navigate } from '../lib/router'
import { explorerSpot } from '../lib/spot'
import { expectedClaim, fillClaim, rankByPsnr, rankMethods, takeawayClaim, unscored } from '../lib/takeaway'
import { useTheme } from '../lib/theme'
import { goTo, reveal } from '../lib/view'
import { SwipeMap } from '../map/SwipeMap'
import { Elapsed, METHOD_ORDER, Methods, MoreSettings, NoRealClouds, RealPairFacts, ScoreNote, type Choice } from './explorer/Setup'
import { DoubtLegend, SideBySide } from './explorer/SideBySide'

type CloudMode = 'drawn' | 'real'
type Status = { status: 'idle' } | { status: 'running'; started: number } | { status: 'error'; error: Error }

export function Explorer({ params, navigate }: { params: Record<string, string>; navigate: Navigate }) {
  const { meta, aois, results } = useData()
  const theme = useTheme()
  const list = useMemo(() => aois.data?.aois ?? [], [aois.data])
  const aoi = pickAoi(list, params.aoi)
  const date = aoi && params.date && aoi.dates.includes(params.date) ? params.date : aoi?.dates[aoi.dates.length - 1]
  const m = meta.data
  // real cloudy scenes (data/real_clouds/): the URL asks for them with cloud=real&t=<cloudy date>
  const realList = useAsync((s) => api.realclouds(s), [], 'realclouds')
  const realSites = realList.data?.pairs ?? {}
  const pairs: RealPair[] = (aoi && realSites[aoi.aoi]) || []
  const mode: CloudMode = params.cloud === 'real' && pairs.length > 0 ? 'real' : 'drawn'
  const pair = mode === 'real' ? (pairs.find((p) => p.t === params.t) ?? pairs[pairs.length - 1]) : null

  const [shown, setShown] = useState(firstLayer(pair))
  /** what the visitor put on the left of the divider, for images and for maps */
  const [beside, setBeside] = useState<{ image?: string; map?: string }>({})
  const [opacity, setOpacity] = useState(1)
  const [cloud, setCloud] = useState(0.25)
  const [seed, setSeed] = useState(0)
  const [methods, setMethods] = useState<MethodId[]>(METHOD_ORDER)
  const [ckpt, setCkpt] = useState<Choice>({ fusion: 'default', classifier: 'default' })
  const [run, setRun] = useState<Status>({ status: 'idle' })
  const [result, setResult] = useState<CompareResult | null>(null)
  /** the settings the result was made with, to say when the controls have moved on */
  const [madeWith, setMadeWith] = useState('')
  const ac = useRef<AbortController | null>(null)
  const viewer = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (m) setCloud(m.cloud.default)
  }, [m])

  // a new scene or another cloud ends the last run and takes its pictures away
  useEffect(() => {
    ac.current?.abort()
    setRun({ status: 'idle' })
    setResult(null)
    const here = !aoi || !date ? [] : pair ? realLayerChoices(aoi, pair, null) : layerChoices(aoi, date, null, { cloud, seed })
    setShown((s) => (here.some((c) => c.id === s && c.url) ? s : firstLayer(pair)))
    // eslint-disable-next-line react-hooks/exhaustive-deps -- a reloaded list brings a new object for the same scene
  }, [aoi?.aoi, date, mode, pair?.t, cloud, seed])

  useEffect(() => () => ac.current?.abort(), [])

  const colors = useMemo(() => seriesColors(METHOD_ORDER, theme), [theme])
  const choices = useMemo(
    () => (aoi && pair ? realLayerChoices(aoi, pair, result) : aoi && date ? layerChoices(aoi, date, result, { cloud, seed }) : []),
    [aoi, date, result, pair, cloud, seed],
  )
  const right = choices.find((c) => c.id === shown && c.url) ?? choices.find((c) => c.url)
  const viewing = parseMethodLayer(right?.id ?? '')
  const sort = isLabelMap(right?.id ?? '') ? 'map' : 'image'
  const left = right ? besideOf(choices, right.id, beside[sort]) : null
  // an agreement map is opaque outside the cloud, where nothing is scored: see through it there
  const agreement = (c?: LayerChoice | null) => (parseMethodLayer(c?.id ?? '')?.product === 'agree' ? c?.url : null)
  const keyed = { left: useKeyedOut(agreement(left)), right: useKeyedOut(agreement(right)) }
  const spot = useMemo(
    () => explorerSpot(choices, right?.id ?? '', m?.classes ?? [], m?.doubt),
    [choices, right?.id, m],
  )

  if (aois.error || !aoi || !date)
    return (
      <div className="page">
        {aois.error ? (
          <ErrorNote error={aois.error} onRetry={aois.reload} />
        ) : aois.loading ? (
          <Spinner label="Loading the sites" />
        ) : (
          <Empty title="No sites found">There are no training or validation scenes in the data folder.</Empty>
        )}
      </div>
    )

  const real = pair !== null
  const place = prettyAoi(aoi.aoi)
  const running = run.status === 'running'
  const settings = JSON.stringify([methods, ckpt])
  const outdated = result !== null && settings !== madeWith
  const prints = smallPrints(choices, result, right?.id ?? '')
  const short = (c?: LayerChoice | null) => (c ? shortName(c, real) : '')
  const picture = (c: LayerChoice | null | undefined, side: 'left' | 'right') => ({
    url: agreement(c) ? (keyed[side] ?? null) : (c?.url ?? null),
    label: short(c),
    pixels: isLabelMap(c?.id ?? ''),
  })
  const ranked = result ? rankMethods(result.methods) : []
  const fills = result ? rankByPsnr(result.methods) : []
  const claim = !result ? null : unscored(result) ? expectedClaim(result.methods) : (fillClaim(fills, result.mode === 'real') ?? takeawayClaim(ranked))
  const realNames = Object.keys(realSites).filter((n) => !n.startsWith('live_'))

  const setMode = (next: CloudMode) =>
    navigate('explorer', next === 'real' ? { aoi: aoi.aoi, date, cloud: 'real', t: pairs[pairs.length - 1]?.t } : { aoi: aoi.aoi, date }, true)

  const start = async () => {
    ac.current?.abort()
    const c = new AbortController()
    ac.current = c
    setRun({ status: 'running', started: Date.now() })
    reveal(viewer.current)
    const model = { methods, fusion_ckpt: ckpt.fusion, classifier_ckpt: ckpt.classifier }
    try {
      const r = pair
        ? await api.realcompare({ aoi: aoi.aoi, t: pair.t, ...model }, c.signal)
        : await api.compare({ aoi: aoi.aoi, date, cloud, seed, ...model }, c.signal)
      if (c.signal.aborted) return
      setResult(r)
      setMadeWith(settings)
      setRun({ status: 'idle' })
      // open on the best fill, or the first in the list when nothing is scored, against the cloudy image it was made from
      const best = rankByPsnr(r.methods)[0]?.method ?? rankMethods(r.methods)[0]?.method ?? METHOD_ORDER.find((id) => r.methods.some((x) => x.method === id && x.status === 'ok'))
      const next = best && methodLayer(pair ? realLayerChoices(aoi, pair, r) : layerChoices(aoi, date, r), best, 'fill')
      if (next) setShown(next)
    } catch (e) {
      if (!c.signal.aborted) setRun({ status: 'error', error: e as Error })
    }
  }

  const showLarge = (id: string) => {
    setShown(id)
    goTo(viewer.current)
  }

  return (
    <div className="page operate">
      <SiteHeader
        aoi={aoi}
        site={<SiteSelect aois={list} value={aoi.aoi} withheld={m?.counts.test_withheld} onChange={(a) => navigate('explorer', { aoi: a })} />}
        note={aoi.split === 'live' ? <LiveNote scores={!pair ? 'synthetic' : pair.t_ref ? 'real' : 'none'} /> : undefined}
      />

      <div className="bench">
        <div className="bench-main" ref={viewer}>
          <div className="bench-say">
            <Takeaway
              label="Result"
              quiet={!claim}
              claim={
                claim ??
                (left && right
                  ? `Drag the divider to compare ${uncapital(short(left))} with ${uncapital(short(right))}.`
                  : 'Choose another picture to compare it with this one.')
              }
            />
            <label className="opacity">
              <span>Opacity</span>
              <input
                className="range"
                type="range"
                min={0}
                max={1}
                step={0.05}
                value={opacity}
                onChange={(e) => setOpacity(Number(e.target.value))}
                style={{ ['--pct' as string]: `${opacity * 100}%` }}
              />
            </label>
          </div>
          <div className={`viewer${running ? ' busy' : ''}`}>
            <SwipeMap
              bounds={aoi.bounds}
              scene={aoi.aoi}
              left={picture(left ?? right, left ? 'left' : 'right')}
              right={left ? picture(right, 'right') : null}
              leftChoice={
                left && right
                  ? { value: left.id, groups: leftGroups(choices, right.id, real), onChange: (id) => setBeside((b) => ({ ...b, [sort]: id })) }
                  : undefined
              }
              spot={spot}
              opacity={opacity}
              label={`Map of ${place}`}
              strip={
                <>
                  <b>{place}</b>
                  {fmtDate(pair?.t ?? date)}
                  {result ? `, ${fmtPct(result.scene.hidden_fraction)} hidden by a ${real ? 'real' : 'drawn'} cloud` : left ? '' : `, ${uncapital(short(right))}`}
                </>
              }
              legend={
                !m ? undefined : viewing?.product === 'doubt' ? (
                  <DoubtLegend steps={m.doubt ?? []} titled />
                ) : viewing?.product === 'lc' || /labels$/.test(right?.id ?? '') ? (
                  <ClassLegend classes={m.classes} />
                ) : undefined
              }
            />
            <Thumbs items={prints} value={right?.id ?? ''} onChange={setShown} label="Picture on show" />
          </div>
        </div>

        <section className="bench-side" aria-labelledby="fill-title">
          <h2 id="fill-title" className="off-paper">
            {real ? 'Fill a real cloud' : 'Cover it with a cloud, then fill the gap'}
          </h2>
          <div className="field-pair">
            <div className="field">
              <span className="field-label">Cloud</span>
              <Segmented
                fill
                label="Drawn or real cloud"
                value={mode}
                onChange={setMode}
                options={[
                  { value: 'drawn', label: 'Drawn' },
                  { value: 'real', label: 'Real', disabled: pairs.length === 0 },
                ]}
              />
            </div>
            <label className="field">
              <span className="field-label">{real ? 'Cloudy date' : 'Date'}</span>
              {pair ? (
                <select className="select" value={pair.t} onChange={(e) => navigate('explorer', { aoi: aoi.aoi, date, cloud: 'real', t: e.target.value }, true)}>
                  {pairs.map((p) => (
                    <option key={p.t} value={p.t}>
                      {fmtDate(p.t)}
                    </option>
                  ))}
                </select>
              ) : (
                <select className="select" value={date} onChange={(e) => navigate('explorer', { aoi: aoi.aoi, date: e.target.value }, true)}>
                  {aoi.dates.map((d) => (
                    <option key={d} value={d}>
                      {fmtDate(d)}
                    </option>
                  ))}
                </select>
              )}
            </label>
            {pairs.length === 0 && !realList.loading && (
              <NoRealClouds aoi={aoi} sites={realNames} failed={!!realList.error} navigate={navigate} />
            )}
          </div>
          {pair ? (
            <RealPairFacts pair={pair} />
          ) : (
            <div className="field-cloud">
              <Slider
                label="Share under cloud"
                value={cloud}
                min={m?.cloud.min ?? 0.05}
                max={m?.cloud.max ?? 0.6}
                step={m?.cloud.step ?? 0.05}
                onChange={setCloud}
                format={(v) => fmtPct(v)}
              />
              <Stepper label="Cloud shape" value={seed} min={0} max={m?.seed_max ?? 0} onChange={setSeed} />
            </div>
          )}
          <Methods
            chosen={methods}
            colors={colors}
            result={result}
            onToggle={(id) => setMethods((ms) => METHOD_ORDER.filter((x) => (x === id ? !ms.includes(id) : ms.includes(x))))}
          />
          <div className="bench-run">
            <button type="button" className="btn primary large" onClick={start} disabled={!methods.length || running} aria-busy={running}>
              {running && <span className="spinner" aria-hidden />}
              {running ? 'Filling' : run.status === 'error' ? 'Try again' : result && !outdated ? 'Fill it again' : 'Fill the gap'}
            </button>
            <p role="status" className={run.status === 'error' ? 'bad-text' : undefined}>
              {run.status === 'error' ? (
                errorText(run.error)
              ) : run.status === 'running' ? (
                <>
                  <Elapsed from={run.started} /> so far. The first run also loads the models.
                </>
              ) : outdated ? (
                'The settings have changed since this result.'
              ) : result ? (
                <>{result.cached ? 'Opened from an earlier run.' : `Done in ${fmtSeconds(result.elapsed)}.`}</>
              ) : (
                'Runs on this computer, in a few seconds. The first run takes longer.'
              )}
            </p>
          </div>
          {result && <ScoreNote result={result} md={results.data?.multidate} />}
          <MoreSettings ckpt={ckpt} setCkpt={setCkpt} />
        </section>
      </div>

      {result && <SideBySide result={result} colors={colors} shown={right?.id ?? ''} onShow={showLarge} />}
    </div>
  )
}
