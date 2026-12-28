import { ChevronRight } from 'lucide-react'
import { useCallback, useMemo, useRef, useState, type ReactNode } from 'react'
import { Disclosure, splitName } from '../components/ui'
import type { Aoi, FusionEval, Gain } from '../lib/api'
import { SPLIT_COLORS } from '../lib/colors'
import { useData } from '../lib/data'
import { fmtCI, fmtDate, fmtLat, fmtLon, fmtSigned, isNum, prettyAoi } from '../lib/format'
import { fusionShortName } from '../lib/checkpoints'
import { carriesSummary } from '../lib/results'
import type { Navigate, Page } from '../lib/router'
import { GlobeMap } from '../map/GlobeMap'

const byName = (a: Aoi, b: Aoi) => a.aoi.localeCompare(b.aoi)

/** The Stage A winner, the study's fill model, over its training seeds (docs/claims.md A1). Since 2026-12-28 the
 *  Explorer's default fill is program M's v2 (post hoc, never test-scored); the scores here stay the winner's. */
const WINNER = /^r2_d5_w64_early__l1_ssim__refine_s(\d+)$/

/** Its PSNR gain over the Gaussian fill on the validation sites, 25% cloud: the range over seeds, how many seeds
 *  have a site-level 95% interval above zero, and the first seed's interval. */
function winnerGain(evals: FusionEval[] | undefined) {
  const runs = (evals ?? [])
    .filter((e) => e.split === 'val' && WINNER.test(e.run))
    .map((e) => ({ seed: Number(WINNER.exec(e.run)?.[1]), g: e.levels.headline_25?.gain?.psnr }))
    .filter((r): r is { seed: number; g: Gain } => !!r.g && isNum(r.g.mean))
    .sort((a, b) => a.seed - b.seed)
  if (!runs.length) return null
  const means = runs.map((r) => r.g.mean as number)
  return {
    lo: Math.min(...means),
    hi: Math.max(...means),
    n: runs.length,
    real: runs.filter((r) => r.g.aoi_ci95 && r.g.aoi_ci95[0] > 0).length,
    sites: runs[0].g.n_aois,
    first: runs[0],
  }
}

/* Claims of record that the API does not serve (it reads val logs only, one classifier seed): fixed here, word for word
   from docs/claims.md. A6 / T4: the U-Net fill with and without radar, PSNR gain over the Gaussian fill, on validation
   and pooled over the withheld test sites. B4 / T6: no fill minus the fusion fill, hidden-pixel mIoU against Dynamic
   World, classifier c01 over 3 seeds. */
const RADAR = { val: { with: 0.38, without: 0.08 }, test: { with: 0.48, without: 0.2 } }
const NO_FILL: { split: string; diff: number; ci95: [number, number] }[] = [
  { split: 'validation', diff: 0.02, ci95: [-0.052, 0.115] },
  { split: 'test sites, pooled', diff: -0.05, ci95: [-0.108, 0.033] },
]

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
          {splitName(aoi.split)} · {aoi.dates.length} dates, {fmtDate(aoi.dates[0])} to {fmtDate(aoi.dates[aoi.dates.length - 1])}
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
        <button className="btn small" disabled={!multi} onClick={() => navigate('change', { aoi: aoi.aoi })}>
          Change
        </button>
        <button className="btn small" disabled={!multi} onClick={() => navigate('provenance', { aoi: aoi.aoi })}>
          Provenance
        </button>
      </div>
      {!multi && <p className="hint">This site has one date, so change and provenance need another site.</p>}
    </div>
  )
}

/** One finding: the claim, the number that carries it, one line on what the number is. */
function Finding({
  claim,
  figure,
  unit,
  children,
  more,
}: {
  claim: ReactNode
  figure?: ReactNode
  unit?: string
  children?: ReactNode
  more?: ReactNode
}) {
  return (
    <article className="finding">
      <h3 className="finding-claim">{claim}</h3>
      <p className="finding-figure">
        {figure}
        {unit && <span className="finding-unit">{unit}</span>}
      </p>
      <p className="finding-detail">{children}</p>
      <div className="finding-more">{more}</div>
    </article>
  )
}

/** "a to b", "a vs b": the joining word set quietly between two figures. */
const Pair = ({ a, b, join }: { a: string; b: string; join: string }) =>
  a === b ? (
    <>{a}</>
  ) : (
    <>
      {a}
      <span className="finding-join"> {join} </span>
      {b}
    </>
  )

interface Step {
  name: string
  what: string
  go: { page: Page; label: string }
  tag?: string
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
  const win = useMemo(() => winnerGain(results.data?.fusion_eval), [results.data])
  const carries = useMemo(() => carriesSummary(results.data?.robustness), [results.data])
  const nSites = counts ? counts.train + counts.val : null
  const nClasses = meta.data?.classes.length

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

  // the chain from a cloudy image to a checked number; each step opens its workspace (with the picked site)
  const steps: Step[] = [
    { name: 'Fill the gap', what: 'From radar and nearby pixels', go: { page: 'explorer', label: 'Explorer' } },
    { name: 'Map land cover', what: `${nClasses ?? 'Five'} classes, per pixel`, go: { page: 'explorer', label: 'Explorer' } },
    { name: 'Compare two dates', what: 'Which pixels changed class', go: { page: 'change', label: 'Change' } },
    { name: 'Screen many dates', what: 'When a change began', go: { page: 'provenance', label: 'Provenance' }, tag: 'Not evaluated' },
    { name: 'Check the numbers', what: 'Every score, with its 95% interval', go: { page: 'results', label: 'Evaluation' } },
  ]

  return (
    <div className="home">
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
            Radar sees through cloud. CRCD‑Net uses Sentinel‑1 radar to fill the cloud gaps in Sentinel‑2 images, then maps land cover and
            how it changes, at {nSites ?? '…'} sites in India and the Gulf.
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
            <span>
              {list.length
                ? `${list.length - mine.length} in the study${mine.length ? `, ${mine.length} live` : ''}`
                : aois.loading
                  ? 'loading'
                  : ''}
            </span>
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
            Fill model <b>{meta.data ? fusionShortName(meta.data.checkpoints.fusion) : '…'}</b>
          </span>
        </div>
      </section>

      <div className="page">
        {/* ---------------------------------------------------------------- findings */}
        <section aria-labelledby="findings">
          <h2 id="findings" className="home-h2">
            What we found
          </h2>
          <p className="home-lede">
            {counts ? `On the ${counts.val} validation sites` : 'On the validation sites'}, with a quarter of each image hidden under
            synthetic cloud. Test‑site figures pool {counts ? `the ${counts.test_withheld}` : 'the'} withheld sites.
          </p>
          <div className="home-findings">
            {win ? (
              <Finding
                claim="With radar, the chosen fill beats the Gaussian fill."
                figure={<Pair a={fmtSigned(win.lo, 2)} b={fmtSigned(win.hi, 2)} join="to" />}
                unit="dB PSNR"
              >
                {win.n} training seed{win.n === 1 ? '' : 's'},{' '}
                {win.real === win.n ? (win.n === 1 ? 'a real gain' : 'each a real gain') : `a real gain in ${win.real} of them`} on the{' '}
                {win.sites ?? counts?.val ?? ''} validation sites
                {win.first.g.aoi_ci95 && (
                  <>
                    ; seed {win.first.seed}&rsquo;s site‑level 95% interval is {fmtSigned(win.first.g.aoi_ci95[0], 2)} to{' '}
                    {fmtSigned(win.first.g.aoi_ci95[1], 2)} dB
                  </>
                )}
                .
              </Finding>
            ) : (
              <Finding claim="The chosen fill against the Gaussian fill" figure="—">
                {results.loading ? 'Reading the saved evaluations…' : 'No evaluation of the chosen fill in logs/ yet.'}
              </Finding>
            )}

            <Finding
              claim="Radar adds about 0.3 dB."
              figure={<Pair a={fmtSigned(RADAR.val.with, 2)} b={fmtSigned(RADAR.val.without, 2)} join="vs" />}
              unit="dB PSNR"
            >
              The same U‑Net with and without radar, on validation, where the no‑radar gain is noise. On the test sites:{' '}
              {fmtSigned(RADAR.test.with, 2)} vs {fmtSigned(RADAR.test.without, 2)}, so radar is not the only thing that helps.
            </Finding>

            <Finding
              claim="A better fill does not give clearly closer agreement with Dynamic World."
              figure={fmtSigned(NO_FILL[0].diff, 3)}
              unit="mIoU, no fill vs fusion fill"
              more={
                <Disclosure summary="The differences">
                  <p className="hint">Classifier c01 over 3 seeds, with site‑level 95% intervals (docs/claims.md, B4 and T6).</p>
                  <div className="telemetry">
                    {NO_FILL.map((c) => (
                      <div className="t-line" key={c.split}>
                        <span className="t-key">No fill − fusion fill, {c.split}</span>
                        <span className="t-val">
                          {fmtSigned(c.diff, 3)} <span className="faint">{fmtCI(c.ci95, 3)}</span>
                        </span>
                      </div>
                    ))}
                  </div>
                </Disclosure>
              }
            >
              On validation, 95% interval {fmtSigned(NO_FILL[0].ci95[0], 3)} to {fmtSigned(NO_FILL[0].ci95[1], 3)}; on the test sites{' '}
              {fmtSigned(NO_FILL[1].diff, 3)}. Neither is a clear difference.
            </Finding>
          </div>
          {carries && (
            <p className="home-carries">
              <b>Beyond the validation masks.</b> {carries}{' '}
              <button type="button" className="btn link" onClick={() => navigate('results')}>
                Fig. 3 on the Evaluation page
              </button>
            </p>
          )}
        </section>

        {/* ---------------------------------------------------------------- the chain, one step per workspace */}
        <section className="home-section" aria-labelledby="steps-title">
          <h2 id="steps-title" className="home-h2">
            What you can do here
          </h2>
          <ol className="home-steps">
            {steps.map(({ name, what, go, tag }) => (
              <li key={name}>
                <button type="button" className="home-step" onClick={() => navigate(go.page, sel ? { aoi: sel } : undefined)}>
                  <span className="step-name">{name}</span>
                  <span className="step-what">{what}</span>
                  {tag && <span className="tag warn">{tag}</span>}
                  <span className="step-go">
                    {go.label} <ChevronRight size={15} strokeWidth={2.2} aria-hidden />
                  </span>
                </button>
              </li>
            ))}
          </ol>
        </section>

        {/* ---------------------------------------------------------------- the caveats and credits, once */}
        <footer className="home-notes">
          <p>
            Land‑cover scores are agreement with Dynamic World (a pretrained model), not ground truth. Most clouds here are synthetic, so
            each fill is checked against the real image; a real cloud is checked against a clear image of a nearby date. Provenance
            screening runs on hand‑set rules and is not evaluated.{' '}
            {counts ? `The ${counts.test_withheld} test sites` : 'The test sites'} are withheld; the app shows none of them, only pooled
            scores.
          </p>
          <p>
            Night lights: NASA GIBS / VIIRS Black Marble. Imagery © Esri, Maxar, Earthstar Geographics. Site positions are the centres of
            the scene footprints.
          </p>
        </footer>
      </div>
    </div>
  )
}
