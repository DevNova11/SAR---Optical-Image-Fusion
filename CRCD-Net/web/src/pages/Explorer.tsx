import { Play, RotateCcw } from 'lucide-react'
import { Fragment, useEffect, useMemo, useRef, useState } from 'react'
import { CompositionBars, GroupedBars } from '../components/charts'
import { ImageTile } from '../components/ImageTile'
import { Callout, Chip, Disclosure, DwCaveat, ErrorNote, FigTitle, Segmented, Slider, SplitBadge, Spinner, Stepper, Takeaway } from '../components/ui'
import { api, type Aoi, type CompareResult, type MethodId, type MethodResult } from '../lib/api'
import { orderSeries, seriesColors } from '../lib/colors'
import { pickAoi, useData } from '../lib/data'
import { bboxKm, fmtDate, fmtLat, fmtLon, fmtNum, fmtPct, fmtSeconds, prettyAoi } from '../lib/format'
import { BASE_LAYERS, layerChoices, methodLayer, parseMethodLayer } from '../lib/layers'
import type { Navigate } from '../lib/router'
import { useKeyedOut } from '../lib/keyout'
import { rankMethods, shortMethod, takeawayClaim } from '../lib/takeaway'
import { useTheme } from '../lib/theme'
import { SwipeMap } from '../map/SwipeMap'

const METHOD_ORDER: MethodId[] = ['baseline', 'fusion', 'cloud_aware']
const METHOD_NOTE: Record<MethodId, string> = {
  baseline: 'Smooths the visible optical into the gap. No radar.',
  fusion: 'A trained network fills the gap from radar and the visible optical.',
  cloud_aware: 'No fill: the classifier sees the cloudy optical, the radar and the cloud mask.',
}
const DEFAULT_LEFT = 's2_rgb'
const SHORT_LAYER: Record<string, string> = {
  s2_nir: 'False colour',
  s1_false: 'Radar',
  dw_labels: 'Labels',
}
const DEFAULT_RIGHT = 's1_false'

type Status = { status: 'idle' } | { status: 'running'; started: number } | { status: 'error'; error: Error }

export function Explorer({ params, navigate }: { params: Record<string, string>; navigate: Navigate }) {
  const { meta, aois } = useData()
  const theme = useTheme()
  const list = useMemo(() => aois.data?.aois ?? [], [aois.data])
  const aoi = pickAoi(list, params.aoi)
  const date = aoi && params.date && aoi.dates.includes(params.date) ? params.date : aoi?.dates[aoi.dates.length - 1]
  const m = meta.data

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

  // a new scene invalidates the last comparison and its layers
  useEffect(() => {
    ac.current?.abort()
    setRun({ status: 'idle' })
    setLast(null)
    setRightId((r) => (r.startsWith('cmp:') ? DEFAULT_RIGHT : r))
  }, [aoi?.aoi, date])

  useEffect(() => () => ac.current?.abort(), [])

  useEffect(() => {
    if (run.status !== 'running') return
    const t = setInterval(() => setNow(Date.now()), 250)
    return () => clearInterval(t)
  }, [run.status])

  const colors = useMemo(() => seriesColors(METHOD_ORDER, theme), [theme])
  const choices = useMemo(() => (aoi && date ? layerChoices(aoi, date, last) : []), [aoi, date, last])
  const ranked = useMemo(() => (last ? rankMethods(last.methods) : []), [last])

  if (aois.error)
    return (
      <div className="page">
        <ErrorNote error={aois.error} onRetry={aois.reload} />
      </div>
    )
  if (!aoi || !date) {
    return (
      <div className="page">
        {aois.loading ? (
          <Spinner label="Loading sites…" />
        ) : (
          <Callout tone="warn">No training or validation scenes were found in the data folder.</Callout>
        )}
      </div>
    )
  }

  const choice = (id: string) => choices.find((c) => c.id === id) ?? choices[0]
  const left = choice(last ? 'cmp:cloud' : DEFAULT_LEFT)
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
    : BASE_LAYERS.filter((l) => l.id !== DEFAULT_LEFT).map((l) => ({
        value: l.id as string,
        label: SHORT_LAYER[l.id] ?? l.label,
        disabled: !choices.find((c) => c.id === l.id)?.url,
      }))

  const start = async () => {
    ac.current?.abort()
    const c = new AbortController()
    ac.current = c
    setRun({ status: 'running', started: Date.now() })
    try {
      const r = await api.compare(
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
      // put the comparison on the map: the cloudy input against the best-agreeing method's fill (or land cover)
      const best = rankMethods(r.methods)[0]?.method ?? r.methods.find((x) => x.status === 'ok')?.method
      const next = best ? methodLayer(layerChoices(aoi, date, r), best, 'fill') : null
      if (next) setRightId(next)
    } catch (e) {
      if (!c.signal.aborted) setRun({ status: 'error', error: e as Error })
    }
  }

  const km = bboxKm(aoi.bounds)
  const claim = takeawayClaim(ranked)
  const showsClasses = right?.id === 'dw_labels' || viewing?.product === 'lc'

  return (
    <div className="page">
      <div className="context-row">
        <div className="stack gap-4">
          <div className="row gap-12 wrap">
            <h1 className="site-name">{prettyAoi(aoi.aoi)}</h1>
            <SplitBadge split={aoi.split} />
          </div>
          <span className="coords num">
            {fmtLat(aoi.center?.[0], 3)} {fmtLon(aoi.center?.[1], 3)}
            {km && ` · ${km[0].toFixed(1)} × ${km[1].toFixed(1)} km`}
          </span>
        </div>
        <div className="context-controls">
          <SitePicker aois={list} value={aoi.aoi} withheld={m?.counts.test_withheld} onChange={(a) => navigate('explorer', { aoi: a })} />
          <Segmented
            label="Acquisition date"
            value={date}
            onChange={(d) => navigate('explorer', { aoi: aoi.aoi, date: d }, true)}
            options={aoi.dates.map((d) => ({ value: d, label: fmtDate(d) }))}
          />
        </div>
      </div>

      <div className="workbench">
        <section className="fig" aria-labelledby="fig1">
          <FigTitle n={1} id="fig1">
            {last
              ? `Same scene, ${fmtPct(last.scene.hidden_fraction)} hidden by a synthetic cloud`
              : `${fmtDate(date)}: drag the divider to compare two layers`}
          </FigTitle>
          <div className="row gap-12 wrap">
            <span className="small muted">
              Left: <b>{left?.label}</b>. Right:
            </span>
            <Segmented label="Right side of Fig. 1" value={right?.id ?? ''} onChange={setRightId} options={rightOptions} />
          </div>
          <SwipeMap
            bounds={aoi.bounds}
            left={side(left)}
            right={side(right)}
            opacity={opacity}
            label={`Map of ${prettyAoi(aoi.aoi)}: left and right layers with a divider`}
          />
          <div className="row gap-16 wrap" style={{ justifyContent: 'space-between' }}>
            {showsClasses ? <ClassLegend /> : <span className="small muted">Drag the handle on the divider, or focus it and use the arrow keys.</span>}
            <label className="row gap-8 small" style={{ width: 280, whiteSpace: 'nowrap' }}>
              <span className="muted">Overlay opacity</span>
              <input
                className="range"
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
        </section>

        <aside className="side" aria-labelledby="cmp-title">
          <div className="panel card stack gap-12">
            <h2 id="cmp-title" className="title-s">
              Cover this scene with a synthetic cloud
            </h2>
            <Slider
              label="Synthetic cloud cover"
              value={cloud}
              min={m?.cloud.min ?? 0.05}
              max={m?.cloud.max ?? 0.6}
              step={m?.cloud.step ?? 0.05}
              onChange={setCloud}
              format={(v) => fmtPct(v)}
            />
            <div className="field">
              <span className="field-label">Methods to run</span>
              <div className="row gap-8 wrap">
                {METHOD_ORDER.map((id) => (
                  <Chip
                    key={id}
                    pressed={methods.includes(id)}
                    color={colors[id]}
                    onClick={() =>
                      setMethods((ms) => (ms.includes(id) ? ms.filter((x) => x !== id) : METHOD_ORDER.filter((x) => x === id || ms.includes(x))))
                    }
                  >
                    {shortMethod(id)}
                  </Chip>
                ))}
              </div>
              {!methods.length && (
                <span className="small" style={{ color: 'var(--bad)' }}>
                  Pick at least one method to run.
                </span>
              )}
            </div>
            {m && (
              <Checkpoints
                seed={seed}
                setSeed={setSeed}
                seedMax={m.seed_max}
                fusion={fusionCkpt}
                setFusion={setFusionCkpt}
                clf={clfCkpt}
                setClf={setClfCkpt}
              />
            )}
            <div className="stack gap-8">
              <button className="btn primary block" onClick={start} disabled={!methods.length || run.status === 'running'}>
                {run.status === 'running' ? (
                  <span className="spinner" aria-hidden />
                ) : last ? (
                  <RotateCcw size={18} aria-hidden />
                ) : (
                  <Play size={18} aria-hidden />
                )}
                {run.status === 'running' ? 'Running…' : last ? 'Run again' : 'Run comparison'}
              </button>
              {run.status === 'running' && (
                <span className="small muted" role="status">
                  <span className="num">{fmtSeconds((now - run.started) / 1000)}</span> on {m?.threads ?? 2} CPU threads. The first run loads the
                  models and can take about 30 s.
                </span>
              )}
              {run.status === 'idle' && last && (
                <span className="small muted">
                  {last.cached ? 'From cache' : `Computed in ${fmtSeconds(last.elapsed)}`} · {fmtPct(last.scene.hidden_fraction)} of valid pixels
                  hidden
                </span>
              )}
              {run.status === 'error' && <ErrorNote error={run.error} onRetry={start} />}
            </div>
          </div>
          <Takeaway claim={claim ?? 'Run the comparison to see which method agrees best with Dynamic World on this scene.'} quiet={!claim}>
            {ranked.length > 0 && (
              <>
                <div className="score-rows">
                  <span className="u">Method</span>
                  <span className="u" style={{ textAlign: 'right' }}>
                    mIoU, hidden
                  </span>
                  <span className="u">PSNR</span>
                  {ranked.map((r) => (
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
              </>
            )}
          </Takeaway>
          <DwCaveat scene />
        </aside>
      </div>

      <section className="section" aria-label="Layers of this date">
        <div className="layer-strip">
          {BASE_LAYERS.map((l) => {
            const c = choices.find((x) => x.id === l.id)
            return (
              <ImageTile
                key={l.id}
                src={c?.url}
                alt={`${l.caption}, ${prettyAoi(aoi.aoi)}, ${date}`}
                caption={`${l.caption}. Click to show it on the right of Fig. 1.`}
                onClick={() => setRightId(l.id)}
                selected={right?.id === l.id}
              />
            )
          })}
        </div>
      </section>

      {last ? (
        <CompareView result={last} colors={colors} />
      ) : (
        <div className="empty section">
          <div className="title-s">Figures 2–4 appear after a comparison run</div>
          <p className="small muted" style={{ marginTop: 6 }}>
            Each method side by side, a scores table, the per‑class agreement and the class mix under the cloud. Press <b>Run comparison</b> in the
            column above.
          </p>
        </div>
      )}
    </div>
  )
}

function SitePicker({ aois, value, onChange, withheld }: { aois: Aoi[]; value: string; onChange: (a: string) => void; withheld?: number }) {
  return (
    <select className="select" aria-label="Site" value={value} onChange={(e) => onChange(e.target.value)}>
      {(['val', 'train', 'unassigned'] as const).map((s) => {
        const items = aois.filter((a) => a.split === s)
        if (!items.length) return null
        return (
          <optgroup key={s} label={s === 'val' ? `Validation (${items.length})` : s === 'train' ? `Training (${items.length})` : 'Other'}>
            {items.map((a) => (
              <option key={a.aoi} value={a.aoi}>
                {prettyAoi(a.aoi)}
              </option>
            ))}
          </optgroup>
        )
      })}
      {withheld ? <option disabled>{withheld} test sites withheld until sign‑off</option> : null}
    </select>
  )
}

function Checkpoints({
  seed,
  setSeed,
  seedMax,
  fusion,
  setFusion,
  clf,
  setClf,
}: {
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
    <Disclosure summary={`Mask seed ${seed} and checkpoints`}>
      <div className="stack gap-12">
        <Stepper label="Mask seed (which cloud shape)" value={seed} min={0} max={seedMax} onChange={setSeed} />
        {(['fusion', 'classifier'] as const).map((k) => {
          const g = m.checkpoints[k]
          const v = k === 'fusion' ? fusion : clf
          const set = k === 'fusion' ? setFusion : setClf
          return (
            <label key={k} className="field">
              <span className="field-label">
                <span>{k === 'fusion' ? 'Fusion checkpoint' : 'Classifier checkpoint'}</span>
                <span className="mono xs muted">{g.env_var}</span>
              </span>
              <select className="select" value={v} onChange={(e) => set(e.target.value)}>
                <option value="default">Default · {g.default?.split('/').pop() ?? 'none found'}</option>
                {g.options.map((o) => (
                  <option key={o.path} value={o.path}>
                    {o.path} {o.status !== 'found' ? `(${o.status})` : ''}
                  </option>
                ))}
              </select>
            </label>
          )
        })}
        <p className="xs muted">Discovered in preference order (Stage A finals win once they exist). Only discovered files can be chosen.</p>
      </div>
    </Disclosure>
  )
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

function CompareView({ result, colors }: { result: CompareResult; colors: Record<string, string> }) {
  const { meta } = useData()
  const classes = meta.data?.classes ?? []
  const ok = result.methods.filter((x) => x.status === 'ok')
  const notOk = result.methods.filter((x) => x.status !== 'ok')
  const scored = orderSeries(
    ok.filter((x) => x.scores.iou_hidden),
    (x) => x.method,
  )
  const best = rankMethods(result.methods)[0]?.method
  return (
    <div className="stack gap-28 section">
      {notOk.map((x) => (
        <div key={x.method} className="notice" role="status">
          <b>{shortMethod(x.method)}</b> is {x.status}: {x.message}
        </div>
      ))}
      {ok
        .filter((x) => x.message)
        .map((x) => (
          <div key={x.method} className="notice">
            <b>{shortMethod(x.method)}:</b> {x.message}
          </div>
        ))}

      <section className="stack gap-16" aria-labelledby="fig2">
        <FigTitle n={2} id="fig2">
          Each method, side by side
        </FigTitle>
        <div className="compare-grid">
          <div className="panel card tight stack gap-12">
            <div className="method-head">
              <i className="swatch round" style={{ background: 'var(--ink-3)' }} aria-hidden />
              <span className="title-s">Reference</span>
            </div>
            <p className="method-note">What the methods were not shown, for checking them.</p>
            <ImageTile
              src={result.reference.input_cloudy}
              alt="Input optical with the synthetic cloud"
              caption={`Input: ${fmtPct(result.scene.hidden_fraction)} hidden by a synthetic cloud`}
            />
            <ImageTile
              src={result.reference.true_optical}
              alt="True cloud-free optical"
              caption="True cloud‑free optical (never shown to the methods)"
            />
            {result.reference.labels && (
              <ImageTile src={result.reference.labels} alt="Dynamic World labels" caption="Dynamic World labels (weak, 5 classes)" />
            )}
          </div>
          {ok.map((x) => (
            <MethodCard key={x.method} r={x} color={colors[x.method]} cloudy={result.reference.input_cloudy} />
          ))}
        </div>
        <ClassLegend checker="Checkerboard: no data or no confident label in a land-cover map; outside the cloud, so not scored, in an agreement map" />
      </section>

      <section className="panel card stack gap-12" aria-labelledby="tab1">
        <h2 id="tab1" className="fig-title">
          <span className="fig-no">Table 1</span>Scores on the hidden pixels of this scene
        </h2>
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
        <p className="small muted measure">
          PSNR and RMSE compare a fill with the true optical (data range 0.5). mIoU and agreement compare land cover with Dynamic World. The
          highlighted row agrees best. {result.disclaimer}
        </p>
      </section>

      {scored.length > 0 && classes.length > 0 && (
        <div className="grid cols-2">
          <section className="panel card stack gap-12" aria-labelledby="fig3">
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
            <p className="small muted">A class absent from the hidden pixels has no bar.</p>
          </section>
          <section className="panel card stack gap-12" aria-labelledby="fig4">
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
      )}
    </div>
  )
}

function MethodCard({ r, color, cloudy }: { r: MethodResult; color: string; cloudy: string }) {
  const agreement = useKeyedOut(r.images.agreement)
  return (
    <div className="panel card tight stack gap-12">
      <div className="method-head">
        <i className="swatch round" style={{ background: color }} aria-hidden />
        <span className="title-s">{shortMethod(r.method)}</span>
      </div>
      <p className="method-note">{METHOD_NOTE[r.method]}</p>
      {r.images.filled ? (
        <ImageTile
          src={r.images.filled}
          alt={`${shortMethod(r.method)}: gap-filled optical`}
          caption="Gap‑filled optical (cloud outlined in white)"
        />
      ) : (
        <ImageTile
          src={cloudy}
          alt="Cloudy optical seen by the classifier"
          caption="No fill: the classifier sees this cloudy image, the radar and the mask"
        />
      )}
      {r.images.landcover && (
        <ImageTile src={r.images.landcover} alt={`${shortMethod(r.method)}: land cover`} caption={`Land cover (${r.classifier} classifier)`} />
      )}
      {agreement && (
        <ImageTile
          src={agreement}
          alt={`${shortMethod(r.method)}: agreement with Dynamic World`}
          caption="Hidden pixels: green agrees with Dynamic World, red disagrees. Checkerboard: outside the cloud, not scored."
        />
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
