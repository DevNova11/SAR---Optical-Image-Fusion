import { Download, Layers, Pause, Play } from 'lucide-react'
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, type CSSProperties } from 'react'
import { Callout, Disclosure, ErrorNote, LiveNote, Segmented, SiteOptions, SplitBadge, Spinner } from '../components/ui'
import { ApiError, api, type AblationStage, type Aoi, type Hotspot, type ProvMapId, type ProvenanceResult } from '../lib/api'
import { useAsync, useData } from '../lib/data'
import { fmtDate, fmtInt, fmtNum, fmtPct, isNum, prettyAoi } from '../lib/format'
import {
  MAX_DATES,
  MIN_DATES,
  PRIORITY_ORDER,
  cropAround,
  describeHotspot,
  filterHotspots,
  fmtHa,
  hotspotsCsv,
  legendShares,
  pickDates,
  toggleDate,
} from '../lib/provenance'
import type { Navigate } from '../lib/router'

const STATIC_DISCLAIMER =
  'Rule-based screening, not an evaluated result. The land-cover maps here come from the hand-set NDVI/SAR rule classifier and the fusion weights from hand-built reliability maps, not the trained models; persistence, sensor evidence, confidence and priority are rule-based scores. None of it was checked against a reference.'

const SAR_COLOR = '#9085e9'
const OPT_COLOR = '#34b27d'

type Tab = 'viewer' | 'maps' | 'register' | 'drill' | 'ablation'

const MAPS: { id: ProvMapId; label: string; what: string }[] = [
  {
    id: 'transition',
    label: 'Transition',
    what: 'What each pixel became between the first and the last date, grouped. “Changed, then changed back” marks pixels that left their class at a middle date and returned.',
  },
  {
    id: 'persistence',
    label: 'Persistence',
    what: 'How steadily a change held: when it began, then the share of later dates in the final class. Drawn over every pixel that changed at any date.',
  },
  {
    id: 'evidence',
    label: 'Sensor evidence',
    what: 'Where the class changed, which signal moved: radar backscatter, optical reflectance, both, or neither by much.',
  },
  {
    id: 'confidence',
    label: 'Confidence',
    what: 'A fixed weighted sum: classifier margin 0.35, persistence 0.30, sensor agreement 0.20, change size 0.15. A score, not a probability.',
  },
  {
    id: 'priority',
    label: 'Priority',
    what: 'A fixed weighted sum: transition severity 0.30, persistence 0.25, change size 0.20, confidence 0.15, area 0.10, cut into four levels.',
  },
]

/** An image in a dark screen that fades in once loaded (and is visible at once when it came from the cache). */
function ScreenImg({ src, alt, className = '', style }: { src: string; alt: string; className?: string; style?: CSSProperties }) {
  const [ok, setOk] = useState(false)
  const img = useRef<HTMLImageElement>(null)
  useLayoutEffect(() => {
    const el = img.current
    setOk(!!el && el.complete && el.naturalWidth > 0)
  }, [src])
  return <img ref={img} src={src} alt={alt} decoding="async" className={`${className}${ok ? ' loaded' : ''}`} style={style} onLoad={() => setOk(true)} />
}

function SiteSelect({ aois, value, onChange }: { aois: Aoi[]; value: string; onChange: (a: string) => void }) {
  return (
    <select className="select" aria-label="Site" value={value} onChange={(e) => onChange(e.target.value)}>
      <SiteOptions aois={aois} detail={(a) => `${a.dates.length} dates`} />
    </select>
  )
}

function download(name: string, text: string, type: string) {
  const url = URL.createObjectURL(new Blob([text], { type }))
  const a = document.createElement('a')
  a.href = url
  a.download = name
  document.body.appendChild(a)
  a.click()
  a.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export function Provenance({ params, navigate }: { params: Record<string, string>; navigate: Navigate }) {
  const { aois } = useData()
  const list = useMemo(
    () =>
      (aois.data?.aois ?? [])
        .filter((a) => a.dates.length >= MIN_DATES)
        .sort((a, b) => (a.split === b.split ? a.aoi.localeCompare(b.aoi) : a.split === 'val' ? -1 : 1)),
    [aois.data],
  )
  const aoi = list.find((a) => a.aoi === params.aoi) ?? list[0]
  const dates = useMemo(() => (aoi ? pickDates(params.dates, aoi.dates) : []), [aoi, params.dates])
  const datesKey = dates.join(',')
  const set = useCallback(
    (p: Record<string, string | undefined>) => navigate('provenance', { aoi: aoi?.aoi, dates: datesKey, ...p }, true),
    [navigate, aoi?.aoi, datesKey],
  )

  // A cached run shows at once; a fresh one (about a minute on a CPU shared with training) waits for a click.
  const peek = useAsync(aoi ? (s) => api.provenance({ aoi: aoi.aoi, dates, peek: true }, s) : null, [aoi?.aoi, datesKey])
  const [requested, setRequested] = useState<string | null>(null)
  const runKey = aoi ? `${aoi.aoi}|${datesKey}` : null
  const wantRun = requested !== null && requested === runKey
  const run = useAsync(wantRun ? (s) => api.provenance({ aoi: aoi!.aoi, dates }, s) : null, [runKey, wantRun])
  const notRunYet = peek.error instanceof ApiError && peek.error.status === 404
  const result: ProvenanceResult | null = run.data ?? peek.data

  const [elapsed, setElapsed] = useState(0)
  useEffect(() => {
    if (!run.loading) return
    const t0 = Date.now()
    setElapsed(0)
    const id = setInterval(() => setElapsed((Date.now() - t0) / 1000), 500)
    return () => clearInterval(id)
  }, [run.loading])

  const [tab, setTab] = useState<Tab>('viewer')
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
        {aois.loading ? <Spinner label="Loading sites…" /> : <Callout tone="warn">No site has two dates, and provenance needs at least two.</Callout>}
      </div>
    )

  const openHotspot = (id: string) => {
    setHotspotId(id)
    setTab('drill')
  }

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="row gap-12 wrap">
            <h1 className="page-title">Provenance</h1>
            <SplitBadge split={aoi.split} />
          </div>
          <p className="page-sub">
            Across a site’s dates: what changed, when it began and whether it held.
          </p>
        </div>
        <div className="prov-head-controls">
          <label className="field">
            <span className="field-label">Site</span>
            <SiteSelect aois={list} value={aoi.aoi} onChange={(a) => navigate('provenance', { aoi: a }, true)} />
          </label>
        </div>
      </div>

      <Callout tone="warn">
        <b>Rule‑based screening, not an evaluated result.</b> Hand‑set rules, not the trained models, and never checked against a reference.{' '}
        <Disclosure summary="What exactly is rule‑based">
          <p className="small">{result?.disclaimer ?? STATIC_DISCLAIMER}</p>
        </Disclosure>
      </Callout>
      {aoi.split === 'live' && <LiveNote />}

      <div className="panel card stack gap-12" style={{ marginTop: 16 }}>
        <div className="row gap-12 wrap" style={{ justifyContent: 'space-between' }}>
          <span className="field-label" style={{ margin: 0 }}>
            <span>
              Dates · {dates.length} of {aoi.dates.length} picked
            </span>
            <span className="faint">
              {MIN_DATES} to {MAX_DATES}, real observations only
            </span>
          </span>
        </div>
        <div className="date-picks" role="group" aria-label="Dates in the run">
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
                {d}
              </button>
            )
          })}
        </div>
      </div>

      <div style={{ marginTop: 20 }} aria-live="polite">
        {run.loading ? (
          <div className="progress-note">
            <Spinner />
            <span>
              Running the rule‑based engine on {dates.length} dates of {prettyAoi(aoi.aoi)}: <span className="num">{Math.floor(elapsed)} s</span>.
              A fresh site takes about a minute; the result is cached, so the next visit is instant.
            </span>
          </div>
        ) : run.error ? (
          <ErrorNote error={run.error} onRetry={run.reload} />
        ) : !result && peek.loading ? (
          <Spinner label="Looking for a cached run…" />
        ) : !result && notRunYet ? (
          <div className="progress-note">
            <span className="grow">
              Not run yet for these {dates.length} dates. The engine takes about a minute the first time, on the same CPU as any training that is
              running.
            </span>
            <button type="button" className="btn primary" onClick={() => setRequested(runKey)}>
              <Play size={16} strokeWidth={2.2} aria-hidden /> Run provenance
            </button>
          </div>
        ) : !result && peek.error ? (
          <ErrorNote error={peek.error} onRetry={peek.reload} />
        ) : null}
      </div>

      {result && result.settings.aoi === aoi.aoi && (
        <Report result={result} tab={tab} setTab={setTab} hotspotId={hotspotId} openHotspot={openHotspot} setHotspotId={setHotspotId} />
      )}
    </div>
  )
}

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
  const n = r.frames.length
  const tabs: { id: Tab; label: string; count?: number }[] = [
    { id: 'viewer', label: 'Temporal viewer', count: n },
    { id: 'maps', label: 'Provenance maps' },
    { id: 'register', label: 'Hotspot register', count: r.hotspots_total },
    { id: 'drill', label: 'Hotspot detail' },
    { id: 'ablation', label: 'Ablation', count: 7 },
  ]
  return (
    <>
      <div className="stat-row" style={{ marginTop: 24 }}>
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

      <div className="utabs" role="tablist" aria-label="Provenance views">
        {tabs.map((t) => (
          <button
            key={t.id}
            type="button"
            role="tab"
            id={`ptab-${t.id}`}
            aria-selected={tab === t.id}
            aria-controls={`ppanel-${t.id}`}
            onClick={() => setTab(t.id)}
          >
            {t.label}
            {t.count !== undefined && <span className="count">{t.count}</span>}
          </button>
        ))}
      </div>

      <div role="tabpanel" id={`ppanel-${tab}`} aria-labelledby={`ptab-${tab}`}>
        {tab === 'viewer' && <Viewer r={r} />}
        {tab === 'maps' && <Maps r={r} />}
        {tab === 'register' && <Register r={r} onOpen={openHotspot} />}
        {tab === 'drill' && <Drill r={r} hotspotId={hotspotId} onPick={setHotspotId} />}
        {tab === 'ablation' && <Ablation key={r.key} r={r} />}
      </div>

      <p className="xs faint" style={{ marginTop: 28 }}>
        Engine: {r.engine.classifier}; {r.engine.fusion}; evaluated: no. Run {r.cached ? 'read from the cache' : `in ${fmtNum(r.elapsed, 0)} s`} ·
        key <span className="mono">{r.key}</span>
      </p>
    </>
  )
}

// ---------------------------------------------------------------- the August 7-stage ablation
function Ablation({ r }: { r: ProvenanceResult }) {
  const [asked, setAsked] = useState(false)
  const a = useAsync(asked ? (s) => api.ablation({ aoi: r.settings.aoi, dates: r.settings.dates }, s) : null, [r.key, asked])
  const x = a.data
  const first = r.settings.dates[0]
  const last = r.settings.dates[r.settings.dates.length - 1]
  const top = x ? Math.max(0.0001, ...x.stages.map((s) => s.changed_fraction ?? 0)) : 1
  const extra = (e: AblationStage['extra'][number]) =>
    e.value === null ? '—' : typeof e.value === 'string' ? e.value : e.kind === 'pct' ? fmtPct(e.value, 1) : Number.isInteger(e.value) ? fmtInt(e.value) : fmtNum(e.value, 2)
  return (
    <div className="stack gap-16" style={{ marginTop: 20 }}>
      <div className="stack gap-4">
        <h2 className="fig-title">
          <span className="fig-no">Ablation</span>What each piece adds, as the August suite ran it
        </h2>
        <p className="small muted" style={{ maxWidth: '76ch' }}>
          Seven stages, each adding one piece: optical alone, radar alone, a fixed blend, a reliability‑weighted blend, land‑cover
          classes, persistence across all {r.settings.dates.length} dates, then the full rule‑based system. Stages 1 to 5 compare{' '}
          {fmtDate(first)} with {fmtDate(last)}; 6 and 7 come from the screening above.
        </p>
      </div>
      {!asked && (
        <div className="row gap-12 wrap">
          <button className="btn" onClick={() => setAsked(true)}>
            <Layers size={18} aria-hidden /> Run the ablation
          </button>
          <span className="small muted">Reuses this screening; the four quick stages take a few seconds.</span>
        </div>
      )}
      {a.loading && <Spinner label="Running the quick stages…" />}
      <ErrorNote error={a.error} onRetry={a.reload} />
      {x && (
        <>
          <div className="table-wrap">
            <table className="table abl-table">
              <thead>
                <tr>
                  <th className="num">Stage</th>
                  <th>What it adds</th>
                  <th className="num">Dates</th>
                  <th>Share of the site flagged</th>
                  <th className="num">Area</th>
                  <th>Also measured</th>
                </tr>
              </thead>
              <tbody>
                {x.stages.map((s) => (
                  <tr key={s.id}>
                    <td className="num">{s.stage}</td>
                    <td>
                      <b>{s.name}</b>
                      <div className="xs muted" style={{ maxWidth: '46ch' }}>{s.what}</div>
                    </td>
                    <td className="num">{s.dates}</td>
                    <td>
                      {s.changed_fraction === null ? (
                        '—'
                      ) : (
                        <div className="abl-share">
                          <span className="abl-bar" aria-hidden>
                            <i style={{ width: `${(100 * s.changed_fraction) / top}%` }} />
                          </span>
                          <span className="num">{fmtPct(s.changed_fraction, 1)}</span>
                          {s.id === 'persistence' && <span className="xs muted">lasting</span>}
                        </div>
                      )}
                    </td>
                    <td className="num">{isNum(s.changed_area_km2) ? `${fmtNum(s.changed_area_km2, 3)} km²` : '—'}</td>
                    <td className="xs">
                      {s.extra.length === 0
                        ? '—'
                        : s.extra.map((e) => (
                            <div key={e.label}>
                              {e.label}: <span className="num">{extra(e)}</span>
                            </div>
                          ))}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="small muted" style={{ maxWidth: '76ch' }}>
            Changes from August, so the rows can be read side by side: stages 1 and 2 use Otsu's threshold like stage 3 (August flagged the top
            15% of differences, so both always read 15%), stage 4 now reports a share, and every share counts only pixels valid at both dates.
            August's prose verdicts are left out.
          </p>
          <Callout tone="warn">{x.disclaimer}</Callout>
          <p className="xs faint">
            {x.cached ? 'Read from the cache' : `Quick stages ran in ${fmtNum(x.elapsed, 1)} s`} · key <span className="mono">{x.key}</span>
          </p>
        </>
      )}
    </div>
  )
}

// ---------------------------------------------------------------- temporal viewer
function Viewer({ r }: { r: ProvenanceResult }) {
  const { meta } = useData()
  const n = r.frames.length
  const [i, setI] = useState(n - 1)
  const [playing, setPlaying] = useState(false)
  useEffect(() => {
    if (!playing) return
    const id = setInterval(() => setI((x) => (x + 1) % n), 1400)
    return () => clearInterval(id)
  }, [playing, n])
  const f = r.frames[Math.min(i, n - 1)]
  const colors = meta.data?.classes ?? []
  const onKey = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') setI((x) => Math.min(n - 1, x + 1))
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') setI((x) => Math.max(0, x - 1))
    else if (e.key === 'Home') setI(0)
    else if (e.key === 'End') setI(n - 1)
    else return
    e.preventDefault()
  }
  const frames: { key: keyof typeof f.images; label: string; note: string }[] = [
    { key: 'optical', label: 'Optical', note: 'Sentinel‑2, one stretch for all dates' },
    { key: 'sar', label: 'Radar', note: 'Sentinel‑1 VV, VH false colour' },
    { key: 'landcover', label: 'Land cover', note: 'rule classifier' },
    { key: 'fused', label: 'Fused representation', note: 'input to the rules, not a fill' },
    { key: 'w_sar', label: 'Radar weight', note: 'hand‑built, dark = optical trusted' },
  ]
  return (
    <div className="stack gap-20">
      <div className="row gap-16" style={{ alignItems: 'flex-start' }}>
        <button
          type="button"
          className="btn small"
          onClick={() => setPlaying((p) => !p)}
          aria-label={playing ? 'Pause the sequence' : 'Play the dates in sequence'}
          style={{ marginTop: 4 }}
        >
          {playing ? <Pause size={15} strokeWidth={2.2} aria-hidden /> : <Play size={15} strokeWidth={2.2} aria-hidden />}
          {playing ? 'Pause' : 'Play'}
        </button>
        <div className="scrubber grow" role="radiogroup" aria-label="Date" onKeyDown={onKey} style={{ ['--n' as string]: n }}>
          <span className="fill" aria-hidden style={{ width: n > 1 ? `calc((100% - 100% / ${n}) * ${i / (n - 1)})` : 0 }} />
          {r.frames.map((fr, k) => (
            <button
              key={fr.date}
              type="button"
              role="radio"
              aria-checked={k === i}
              tabIndex={k === i ? 0 : -1}
              className={k < i ? 'past' : undefined}
              onClick={() => {
                setPlaying(false)
                setI(k)
              }}
            >
              <span className="stop" aria-hidden>
                {k + 1}
              </span>
              <span className="d">{fr.date}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="prov-frames">
        {frames.map((x) => (
          <figure key={x.key}>
            <figcaption>
              {x.label} <span>{x.note}</span>
            </figcaption>
            <div className="screen">
              <ScreenImg src={f.images[x.key]} alt={`${x.label}, ${f.date}`} />
            </div>
          </figure>
        ))}
        <figure>
          <figcaption>
            Mean weight per date <span>hand‑built reliability</span>
          </figcaption>
          <div className="panel card tight stack gap-12" style={{ flex: 1 }}>
            <div className="row gap-16 xs muted">
              <span className="row gap-4">
                <i className="swatch" style={{ background: SAR_COLOR }} aria-hidden /> Radar
              </span>
              <span className="row gap-4">
                <i className="swatch" style={{ background: OPT_COLOR }} aria-hidden /> Optical
              </span>
            </div>
            <div className="relbars">
              {r.frames.map((fr, k) => {
                const s = fr.w_sar_mean ?? 0
                const o = fr.w_opt_mean ?? 0
                const tot = s + o || 1
                return (
                  <div key={fr.date} className={`relbar${k === i ? ' on' : ''}`}>
                    <span>{fr.date}</span>
                    <span className="track" aria-hidden>
                      <i style={{ width: `${(s / tot) * 100}%`, background: SAR_COLOR }} />
                      <i style={{ width: `${(o / tot) * 100}%`, background: OPT_COLOR }} />
                    </span>
                    <span>
                      {fmtNum(fr.w_sar_mean, 2)} · {fmtNum(fr.w_opt_mean, 2)}
                    </span>
                  </div>
                )
              })}
            </div>
          </div>
        </figure>
      </div>

      <section className="panel card stack gap-12" aria-labelledby="pv-classes">
        <h2 id="pv-classes" className="fig-title">
          Land cover per date <span className="faint">rule classifier, share of the site</span>
        </h2>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Class</th>
                {r.frames.map((fr, k) => (
                  <th key={fr.date} className="num" aria-current={k === i ? 'date' : undefined}>
                    {fr.date}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {r.classes.map((c, ci) => (
                <tr key={c}>
                  <td>
                    <span className="row gap-8">
                      <i className="swatch" style={{ background: colors.find((x) => x.name === c)?.color }} aria-hidden />
                      {c}
                    </span>
                  </td>
                  {r.frames.map((fr, k) => (
                    <td key={fr.date} className="num" style={k === i ? { color: 'var(--ink)', fontWeight: 600 } : undefined}>
                      {fmtPct(fr.class_fractions[ci], 1)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}

// ---------------------------------------------------------------- provenance maps
function Maps({ r }: { r: ProvenanceResult }) {
  const [m, setM] = useState<ProvMapId>('priority')
  const def = MAPS.find((x) => x.id === m)!
  const last = r.frames[r.frames.length - 1]
  const first = r.frames[0]
  const rows = legendShares(r.legends[m], r.map_shares[m])
  const max = Math.max(1e-9, ...rows.map((x) => x.fraction ?? 0))
  return (
    <div className="stack gap-20">
      <Segmented label="Map" value={m} onChange={setM} options={MAPS.map((x) => ({ value: x.id, label: x.label }))} />
      <div className="prov-map">
        <figure className="figure">
          <div className="screen">
            <ScreenImg className="under" src={last.images.optical} alt={`Optical image, ${last.date}`} />
            <ScreenImg className="over" src={r.maps[m]} alt={`${def.label} map over the last date`} />
          </div>
          <figcaption>
            {def.label} over the optical image of {last.date}, greyed. Pixels with nothing to show are left clear.
          </figcaption>
        </figure>
        <div className="stack gap-16">
          <div>
            <h2 className="title-s">{def.label}</h2>
            <p className="small muted" style={{ marginTop: 6 }}>
              {def.what}
            </p>
          </div>
          <div className="levels" role="list" aria-label={`${def.label} levels, share of the site`}>
            {rows.map((x) => (
              <div className="level-row" role="listitem" key={x.id}>
                <i className="swatch" style={{ background: x.color }} aria-hidden />
                <span>{x.label}</span>
                <span className="v">{x.fraction === null ? '—' : fmtPct(x.fraction, 1)}</span>
                <span className="bar" aria-hidden>
                  <i style={{ width: `${((x.fraction ?? 0) / max) * 100}%`, background: x.color }} />
                </span>
              </div>
            ))}
          </div>
          <p className="xs faint">Share of the whole site. Counted over the pixels this map draws.</p>
        </div>
      </div>
      <div className="grid cols-2">
        {[first, last].map((fr, k) => (
          <figure className="figure" key={fr.date}>
            <figcaption>
              <b>{k === 0 ? 'First date' : 'Last date'}</b> · land cover, rule classifier · {fr.date}
            </figcaption>
            <div className="screen">
              <ScreenImg src={fr.images.landcover} alt={`Rule land cover, ${fr.date}`} />
            </div>
          </figure>
        ))}
      </div>
    </div>
  )
}

// ---------------------------------------------------------------- hotspot register
function PriorityLabel({ level, legend }: { level: string; legend: { id: string; label: string; color: string }[] }) {
  const e = legend.find((x) => x.id === level)
  return (
    <span className="prio">
      <i className="swatch round" style={{ background: e?.color }} aria-hidden />
      {e?.label ?? level}
    </span>
  )
}

const PAGE = 50

function Register({ r, onOpen }: { r: ProvenanceResult; onOpen: (id: string) => void }) {
  const [levels, setLevels] = useState<Set<string>>(new Set())
  const [shown, setShown] = useState(PAGE)
  const rows = useMemo(() => filterHotspots(r.hotspots, levels), [r.hotspots, levels])
  const counts = useMemo(() => {
    const c: Record<string, number> = {}
    for (const h of r.hotspots) c[h.priority_level] = (c[h.priority_level] ?? 0) + 1
    return c
  }, [r.hotspots])
  const toggle = (l: string) =>
    setLevels((s) => {
      const n = new Set(s)
      if (n.has(l)) n.delete(l)
      else n.add(l)
      return n
    })
  const base = `provenance_${r.settings.aoi}_${r.settings.dates[0]}_${r.settings.dates[r.settings.dates.length - 1]}`
  return (
    <div className="stack gap-12">
      <div className="reg-tools">
        <div className="row gap-8 wrap" role="group" aria-label="Filter by rule-based priority">
          {PRIORITY_ORDER.map((l) => (
            <button key={l} type="button" className="chip" aria-pressed={levels.has(l)} disabled={!counts[l]} onClick={() => toggle(l)}>
              <PriorityLabel level={l} legend={r.legends.priority} /> <span className="num faint">{counts[l] ?? 0}</span>
            </button>
          ))}
        </div>
        <div className="row gap-8">
          <button
            type="button"
            className="btn small"
            onClick={() => download(`${base}.csv`, hotspotsCsv(rows, { aoi: r.settings.aoi, dates: r.settings.dates }), 'text/csv')}
          >
            <Download size={15} strokeWidth={2} aria-hidden /> CSV
          </button>
          <button
            type="button"
            className="btn small"
            onClick={() =>
              download(
                `${base}.json`,
                JSON.stringify({ note: r.disclaimer, settings: r.settings, engine: r.engine, hotspots: rows }, null, 2),
                'application/json',
              )
            }
          >
            <Download size={15} strokeWidth={2} aria-hidden /> JSON
          </button>
        </div>
      </div>
      {r.hotspots.length < r.hotspots_total && (
        <p className="xs muted">
          The top {r.hotspots.length} of {r.hotspots_total} hotspots by rank are listed.
        </p>
      )}
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th className="num">Rank</th>
              <th>Priority</th>
              <th>Change</th>
              <th className="num">Area</th>
              <th>First seen</th>
              <th>Persistence</th>
              <th>Sensor evidence</th>
              <th className="num">Confidence</th>
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, shown).map((h) => (
              <tr
                key={h.hotspot_id}
                className="clickable"
                tabIndex={0}
                onClick={() => onOpen(h.hotspot_id)}
                onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), onOpen(h.hotspot_id))}
                aria-label={`Open hotspot ${h.hotspot_id}`}
              >
                <td className="num">{h.rank}</td>
                <td>
                  <PriorityLabel level={h.priority_level} legend={r.legends.priority} />
                </td>
                <td>
                  {h.previous_class} → {h.current_class}
                </td>
                <td className="num">{fmtHa(h.area_hectares)}</td>
                <td className="num" style={{ textAlign: 'left' }}>
                  {h.first_detected}
                </td>
                <td>{h.persistence_level}</td>
                <td>{r.legends.evidence.find((e) => e.id === h.sensor_attribution)?.label ?? h.sensor_attribution}</td>
                <td className="num">{fmtNum(h.confidence, 2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.length > shown && (
        <button type="button" className="btn small" style={{ alignSelf: 'flex-start' }} onClick={() => setShown((s) => s + PAGE * 4)}>
          Show more ({rows.length - shown} left)
        </button>
      )}
      {!rows.length && <p className="small muted">No hotspot at these priority levels.</p>}
    </div>
  )
}

// ---------------------------------------------------------------- hotspot detail
function Crop({ images, bbox, shape, label }: { images: string[]; bbox: Hotspot['bounding_box']; shape: [number, number]; label: string }) {
  const c = cropAround(bbox, shape)
  return (
    <figure className="figure">
      <div
        className="crop"
        role="img"
        aria-label={label}
        style={{
          backgroundImage: images.map((u) => `url("${u}")`).join(', '),
          backgroundSize: images.map(() => c.bgSize).join(', '),
          backgroundPosition: images.map(() => c.bgPosition).join(', '),
        }}
      >
        <span className="box" style={c.box} />
      </div>
      <figcaption>{label}</figcaption>
    </figure>
  )
}

function Meter({ label, value, color }: { label: string; value: number; color?: string }) {
  return (
    <div className="meter">
      <span>{label}</span>
      <span className="v">{fmtNum(value, 2)}</span>
      <span className="bar" aria-hidden>
        <i style={{ width: `${Math.max(0, Math.min(1, value)) * 100}%`, background: color }} />
      </span>
    </div>
  )
}

function Drill({ r, hotspotId, onPick }: { r: ProvenanceResult; hotspotId: string | null; onPick: (id: string) => void }) {
  const { meta } = useData()
  const h = r.hotspots.find((x) => x.hotspot_id === hotspotId) ?? r.hotspots[0]
  if (!h) return <p className="small muted">The rules found no hotspot on these dates.</p>
  const first = r.frames[0]
  const last = r.frames[r.frames.length - 1]
  const colors = meta.data?.classes ?? []
  const prio = r.legends.priority.find((x) => x.id === h.priority_level)
  const centreDiffers =
    h.trajectory.length > 0 && (h.trajectory[0] !== h.previous_class || h.trajectory[h.trajectory.length - 1] !== h.current_class)
  return (
    <div className="stack gap-20">
      <label className="field" style={{ maxWidth: 520 }}>
        <span className="field-label">Hotspot</span>
        <select className="select" value={h.hotspot_id} onChange={(e) => onPick(e.target.value)}>
          {r.hotspots.map((x) => (
            <option key={x.hotspot_id} value={x.hotspot_id}>
              #{x.rank} · {x.previous_class} → {x.current_class} · {fmtHa(x.area_hectares)} · {x.priority_level.toLowerCase()}
            </option>
          ))}
        </select>
      </label>
      <div className="drill">
        <div className="stack gap-16">
          <div className="crops">
            <Crop images={[first.images.optical]} bbox={h.bounding_box} shape={r.shape} label={`Optical, ${first.date}`} />
            <Crop images={[last.images.optical]} bbox={h.bounding_box} shape={r.shape} label={`Optical, ${last.date}`} />
            <Crop images={[r.maps.priority, last.images.optical]} bbox={h.bounding_box} shape={r.shape} label="Priority over the last date" />
          </div>
          <p>{describeHotspot(h)}</p>
          <p className="xs faint">
            {h.hotspot_id} · centre row {h.centroid_rc[0]}, column {h.centroid_rc[1]} · {fmtInt(h.area_pixels)} pixels of 10 m ·{' '}
            {h.observations} observations
          </p>
        </div>
        <div className="stack gap-16">
          <div className="row gap-12 wrap">
            <span className="prio" style={{ fontSize: 18 }}>
              <i className="swatch round" style={{ background: prio?.color }} aria-hidden />
              {prio?.label ?? h.priority_level} priority
            </span>
            <span className="tag warn">Rule‑based, not evaluated</span>
          </div>
          <div className="meters">
            <Meter label="Priority score" value={h.priority_score} color={prio?.color} />
            <Meter label="Confidence score" value={h.confidence} />
            <Meter label="Persistence" value={h.persistence_score} />
            <Meter label="Change size" value={h.change_magnitude} />
            <Meter label="Radar evidence" value={h.sar_evidence} color={SAR_COLOR} />
            <Meter label="Optical evidence" value={h.optical_evidence} color={OPT_COLOR} />
            <Meter label="Sensor agreement" value={h.sensor_agreement} />
          </div>
          <p className="xs faint">Every bar is a 0 to 1 score from fixed rules; none is a probability.</p>
        </div>
      </div>
      <section className="stack gap-12" aria-labelledby="pd-traj">
        <h2 id="pd-traj" className="fig-title">
          Trajectory <span className="faint">class at the hotspot’s centre pixel, per date (rule classifier)</span>
        </h2>
        <p className="small muted" style={{ maxWidth: '78ch' }}>
          The change above ({h.previous_class} → {h.current_class}) is the majority over the whole hotspot; this row is one pixel at its centre,
          so it can differ.
          {centreDiffers && <b style={{ color: 'var(--ink)' }}> Here it does: read the change from the maps, not from this row.</b>} Outlined dates
          differ from {h.previous_class}.
        </p>
        <div className="traj">
          {h.trajectory.map((c, k) => (
            <div key={k} className={c !== h.previous_class ? 'differs' : undefined}>
              <span className="t">{r.settings.dates[k] ?? `T${k + 1}`}</span>
              <span className="c">
                <i className="swatch" style={{ background: colors.find((x) => x.name === c)?.color }} aria-hidden />
                {c}
              </span>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
