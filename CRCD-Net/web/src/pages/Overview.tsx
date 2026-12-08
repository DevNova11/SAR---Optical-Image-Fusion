import { ArrowLeftRight, ChartColumn, ChevronRight, History, Info, Layers, ScanEye, type LucideIcon } from 'lucide-react'
import { useCallback, useMemo, useRef, useState } from 'react'
import { Disclosure, splitName, WithIds } from '../components/ui'
import type { Aoi } from '../lib/api'
import { SPLIT_COLORS } from '../lib/colors'
import { useData } from '../lib/data'
import { fmtCI, fmtDate, fmtLat, fmtLon, fmtSigned, prettyAoi } from '../lib/format'
import { ciVerdict, contrastLabel, fillHeadline, noFillContrasts } from '../lib/results'
import type { Navigate, Page } from '../lib/router'
import { GlobeMap } from '../map/GlobeMap'

const byName = (a: Aoi, b: Aoi) => a.aoi.localeCompare(b.aoi)

/** One site in the docked list: split light, name, number of dates. */
function SiteRow({ aoi, picked, onPick }: { aoi: Aoi; picked: boolean; onPick: (a: string) => void }) {
  return (
    <button type="button" className="site-row" aria-pressed={picked} onClick={() => onPick(aoi.aoi)}>
      <i className="swatch round" style={{ background: SPLIT_COLORS.dark[aoi.split] }} aria-hidden />
      <span>{prettyAoi(aoi.aoi)}</span>
      <span className="n" aria-label={`${aoi.dates.length} dates`}>
        {aoi.dates.length}
      </span>
    </button>
  )
}

/** The picked site: name, dates, place, and the three workspaces it opens in. */
function SitePick({ aoi, navigate }: { aoi: Aoi | undefined; navigate: Navigate }) {
  if (!aoi) return <p className="hint">Pick a site on the globe or in the list to open it in a workspace.</p>
  const multi = aoi.dates.length >= 2
  return (
    <div className="stack gap-12">
      <div>
        <p className="name">{prettyAoi(aoi.aoi)}</p>
        <p className="when">
          {splitName(aoi.split)} · {aoi.dates.length} dates, {fmtDate(aoi.dates[0])} to{' '}
          {fmtDate(aoi.dates[aoi.dates.length - 1])}
          {aoi.center && (
            <>
              <br />
              {fmtLat(aoi.center[0], 3)} {fmtLon(aoi.center[1], 3)}
            </>
          )}
        </p>
      </div>
      <div className="row gap-8 wrap">
        <button className="btn primary small" onClick={() => navigate('explorer', { aoi: aoi.aoi })}>
          Explore
        </button>
        <button className="btn small" disabled={!multi} onClick={() => navigate('provenance', { aoi: aoi.aoi })}>
          Provenance
        </button>
        <button className="btn small" disabled={!multi} onClick={() => navigate('change', { aoi: aoi.aoi })}>
          Change
        </button>
      </div>
      {!multi && <p className="hint">This site has one date, so change and provenance need another site.</p>}
    </div>
  )
}

interface ChainStage {
  name: string
  what: string
  Icon: LucideIcon
  tag?: { text: string; tone: 'ok' | 'warn' | 'quiet' }
  go?: { page: Page; label: string }
}

export function Overview({ navigate, initialAoi }: { navigate: Navigate; initialAoi?: string }) {
  const { meta, aois, results } = useData()
  const list = useMemo(() => aois.data?.aois ?? [], [aois.data])
  const val = useMemo(() => list.filter((a) => a.split === 'val').sort(byName), [list])
  const train = useMemo(() => list.filter((a) => a.split !== 'val' && a.split !== 'live').sort(byName), [list])
  const mine = useMemo(() => list.filter((a) => a.split === 'live').sort(byName), [list])
  const [sel, setSel] = useState<string | undefined>(initialAoi)
  const selected = list.find((a) => a.aoi === sel)
  const counts = meta.data?.counts
  const res = results.data
  const fill = res ? fillHeadline(res.fusion_eval) : null
  const lc = noFillContrasts(res?.landcover[0])
  const lcAllZero = lc.length > 0 && lc.every((c) => ciVerdict(c.ci95) === 'no difference')
  const waiting = results.loading ? 'Reading the saved evaluations…' : null
  const nSites = counts ? counts.train + counts.val : null
  const nClasses = meta.data?.classes.length
  const fusionName = meta.data?.checkpoints.fusion.default?.split('/').pop()?.replace('.pt', '')

  // the globe sits between the copy on the left and the docked site list on the right
  const stage = useRef<HTMLElement>(null)
  // wide screens float the globe behind the copy; narrower ones give it a frame of its own, so it can fill more of it
  const [wide] = useState(() => typeof window !== 'undefined' && window.innerWidth > 1500)
  // (below 1500 px the stylesheet stacks the copy above the globe, so the globe just centres in its own frame)
  const focusPadding = useCallback(() => {
    const w = stage.current?.clientWidth ?? 0
    if (window.innerWidth <= 1500 || w === 0) return { left: 0, right: 0, top: 0, bottom: 0 }
    return { left: Math.min(520, w * 0.4) + 40, right: 330, top: 0, bottom: 0 }
  }, [])

  const chain: ChainStage[] = [
    {
      name: 'Fill the gap',
      what: 'Hide part of a clear image, then fill it from radar and the pixels around it.',
      Icon: ScanEye,
      go: { page: 'explorer', label: 'Explorer' },
    },
    {
      name: 'Map land cover',
      what: `${nClasses ?? 'Five'} classes, scored against Dynamic World, not ground truth.`,
      Icon: Layers,
      go: { page: 'explorer', label: 'Explorer' },
    },
    {
      name: 'Compare two dates',
      what: 'Which pixels changed class: urban gain, vegetation loss, water.',
      Icon: ArrowLeftRight,
      go: { page: 'change', label: 'Change' },
    },
    {
      name: 'Screen many dates',
      what: 'When a change began and whether it held, by hand‑set rules.',
      Icon: History,
      tag: { text: 'Not evaluated', tone: 'warn' },
      go: { page: 'provenance', label: 'Provenance' },
    },
    {
      name: 'Check the numbers',
      what: 'Every score with its 95% interval, on sites kept out of training.',
      Icon: ChartColumn,
      go: { page: 'results', label: 'Evaluation' },
    },
  ]

  return (
    <div>
      {/* ---------------------------------------------------------------- the stage: the night Earth */}
      <section className="stage" ref={stage} aria-labelledby="stage-title">
        <div className="globe-stage">
          <GlobeMap aois={list} selected={sel} onSelect={setSel} focusPadding={focusPadding} fill={wide ? 0.6 : 0.88} />
        </div>
        <div className="stage-copy">
          <h1 id="stage-title" className="stage-title">
            See the ground through the clouds.
          </h1>
          <p className="stage-sub">
            Radar sees through cloud. CRCD‑Net uses Sentinel‑1 radar to fill the cloud gaps in Sentinel‑2 images, then maps land cover and how it
            changes, at {nSites ?? '…'} sites in India and the Gulf.
          </p>
          <div className="stage-actions">
            <button className="btn primary" onClick={() => navigate('explorer', { aoi: sel })}>
              Open the explorer
            </button>
            <button className="btn" onClick={() => navigate('live')}>
              Pull any area
            </button>
            <button className="btn link" onClick={() => navigate('results')}>
              See the evaluation <ChevronRight size={18} strokeWidth={2} aria-hidden />
            </button>
          </div>
          <div className="stage-legend">
            <span>
              <i className="swatch round" style={{ background: SPLIT_COLORS.dark.val }} aria-hidden /> Validation sites, the ones scored
            </span>
            <span>
              <i className="swatch round" style={{ background: SPLIT_COLORS.dark.train }} aria-hidden /> Training sites
            </span>
            {mine.length > 0 && (
              <span>
                <i className="swatch round" style={{ background: SPLIT_COLORS.dark.live }} aria-hidden /> Your live areas, outside the study
              </span>
            )}
          </div>
        </div>

        <aside className="site-panel" aria-labelledby="site-panel-title">
          <div className="site-panel-head">
            <h2 id="site-panel-title">Sites</h2>
            <span>{list.length ? `${list.length - mine.length} in the study${mine.length ? `, ${mine.length} live` : ''}` : aois.loading ? 'loading' : ''}</span>
          </div>
          <div className="site-list">
            {val.length > 0 && (
              <>
                <p className="site-group">Validation · {val.length}</p>
                {val.map((a) => (
                  <SiteRow key={a.aoi} aoi={a} picked={a.aoi === sel} onPick={setSel} />
                ))}
              </>
            )}
            {train.length > 0 && (
              <>
                <p className="site-group">Training · {train.length}</p>
                {train.map((a) => (
                  <SiteRow key={a.aoi} aoi={a} picked={a.aoi === sel} onPick={setSel} />
                ))}
              </>
            )}
            {mine.length > 0 && (
              <>
                <p className="site-group">Your live areas · {mine.length}</p>
                {mine.map((a) => (
                  <SiteRow key={a.aoi} aoi={a} picked={a.aoi === sel} onPick={setSel} />
                ))}
              </>
            )}
            {aois.error && <p className="site-group">The site list did not load.</p>}
          </div>
          <div className="site-pick" aria-live="polite">
            <SitePick aoi={selected} navigate={navigate} />
          </div>
        </aside>

        <div className="stage-foot" aria-label="About the data">
          <span>
            Training <b>{counts?.train ?? '…'}</b>
          </span>
          <span>
            Validation <b>{counts?.val ?? '…'}</b>
          </span>
          <span>
            Test, withheld <b>{counts?.test_withheld ?? '…'}</b>
          </span>
          <span>
            Radar + optical scenes <b>{counts?.scenes ?? '…'}</b>
          </span>
          <span>
            Land‑cover classes <b>{nClasses ?? '…'}</b>
          </span>
          <span title={meta.data?.checkpoints.fusion.default ?? ''}>
            Fill model <b>{fusionName ?? 'none'}</b>
          </span>
        </div>
      </section>

      <div className="page">
        {/* ---------------------------------------------------------------- the chain */}
        <section aria-labelledby="chain-title">
          <h2 id="chain-title" className="home-h2">
            What you can do here
          </h2>
          <div className="chain">
            {chain.map(({ name, what, Icon, tag, go }) => {
              const body = (
                <>
                  <Icon className="c-icon" size={22} strokeWidth={1.8} aria-hidden />
                  <span className="c-name">{name}</span>
                  <span className="c-what">{what}</span>
                  {tag && <span className={`tag ${tag.tone}`}>{tag.text}</span>}
                  {go && (
                    <span className="c-go">
                      {go.label} <ChevronRight size={15} strokeWidth={2.2} aria-hidden />
                    </span>
                  )}
                </>
              )
              return go ? (
                <button key={name} type="button" className="chain-stage" onClick={() => navigate(go.page, sel ? { aoi: sel } : undefined)}>
                  {body}
                </button>
              ) : (
                <div key={name} className="chain-stage">
                  {body}
                </div>
              )
            })}
          </div>
        </section>

        {/* ---------------------------------------------------------------- findings */}
        <section className="section" aria-labelledby="findings">
          <h2 id="findings" className="home-h2">
            What we found
          </h2>
          <p>{counts ? `On the ${counts.val} validation sites, with a quarter of each image hidden under synthetic cloud.` : 'With a quarter of each image hidden under synthetic cloud.'}</p>
          <div className="findings">
            <article className="bento-cell">
              {fill && fill.median !== null ? (
                <>
                  <p className="claim">With radar, a trained fill beats the Gaussian fill.</p>
                  <p className="figure-big">
                    {fmtSigned(fill.median, 2)}
                    <small>dB PSNR, median</small>
                  </p>
                  <p className="detail">
                    Median of {fill.n} runs; the 95% interval is above zero in {fill.ciAboveZero} of them.
                  </p>
                </>
              ) : (
                <p className="detail">{waiting ?? 'No fusion evaluation in logs/ yet.'}</p>
              )}
            </article>

            <article className="bento-cell">
              {fill && fill.noSar.range ? (
                <>
                  <p className="claim">Without radar, the same fill gains at most {fmtSigned(fill.noSar.range[1], 2)} dB.</p>
                  <p className="detail">So the radar is what helps the fill.</p>
                </>
              ) : (
                <p className="detail">{waiting ?? 'No no‑radar ablation in logs/ yet.'}</p>
              )}
            </article>

            <article className="bento-cell">
              {lc.length ? (
                <>
                  <p className="claim">
                    {lcAllZero
                      ? 'A better fill does not give better land cover than skipping the fill.'
                      : 'Land cover after filling: the evidence is mixed.'}
                  </p>
                  <p className="detail">
                    {lcAllZero
                      ? 'Skipping the fill and classifying directly scores the same as every fill (each 95% interval includes zero).'
                      : 'mIoU difference between the no‑fill classifier and each fill:'}
                  </p>
                  <Disclosure summary="The differences">
                    <div className="telemetry">
                      {lc.map((c) => (
                        <div className="t-line" key={c.name}>
                          <span className="t-key">
                            <WithIds text={contrastLabel(c.name)} />
                          </span>
                          <span className="t-val">
                            {fmtSigned(c.diff, 3)} <span className="faint">{fmtCI(c.ci95, 3)}</span>
                          </span>
                        </div>
                      ))}
                    </div>
                  </Disclosure>
                </>
              ) : (
                <p className="detail">{waiting ?? 'No land‑cover benchmark in logs/ yet.'}</p>
              )}
            </article>
          </div>
          <p className="small muted" style={{ marginTop: 16, display: 'flex', gap: 8, alignItems: 'flex-start' }}>
            <Info size={16} strokeWidth={2} style={{ flex: 'none', marginTop: 2 }} aria-hidden />
            Land‑cover scores are agreement with Dynamic World (a pretrained model), not ground truth. Clouds are synthetic, so every fill is checked
            against the real image.
          </p>
          <p className="xs faint" style={{ marginTop: 8 }}>
            Night lights: NASA GIBS / VIIRS Black Marble. Imagery © Esri, Maxar, Earthstar Geographics. Site positions are the centres of the scene
            footprints.
          </p>
        </section>
      </div>
    </div>
  )
}
