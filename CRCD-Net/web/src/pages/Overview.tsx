import { lazy, Suspense, useEffect, useMemo, useRef, useState, type RefObject } from 'react'
import clear from '../assets/home/clear.webp'
import cloudy from '../assets/home/cloudy.webp'
import dates from '../assets/home/dates.webp'
import example from '../assets/home/example.json'
import fill from '../assets/home/fill.webp'
import radar from '../assets/home/radar.webp'
import { DotCIChart } from '../components/charts'
import { FadeImg } from '../components/ImageTile'
import { fetched } from '../components/PageGuard'
import { BasemapCredit, Print, PrintScale, Thumbs, type Thumb } from '../components/Print'
import { SiteSelect } from '../components/SiteHeader'
import { ErrorNote, Spinner, SplitBadge } from '../components/ui'
import { Uncover } from '../components/Uncover'
import { layerUrl, type Aoi, type Bounds } from '../lib/api'
import { SLOTS } from '../lib/colors'
import { pickAoi, useData } from '../lib/data'
import { fmtDate, fmtGap, fmtPct, keepUnits, prettyAoi } from '../lib/format'
import { classifierFamily, homeDateRows } from '../lib/multidate'
import { homeFindings, homeRows } from '../lib/results'
import type { Navigate } from '../lib/router'
import { useTheme } from '../lib/theme'
import { Changed } from './home/Changed'

const GlobeMap = lazy(fetched(() => import('../map/GlobeMap').then((m) => ({ default: m.GlobeMap }))))

/* The first screen's example is real and was picked by rule, not by eye (tools/make_home_example.py): of the 24 real
   cloudy scenes with a clear image nearby, one of the two whose gain by the study's fill is in the middle. */
const BOUNDS = example.bounds as Bounds
const day = fmtDate(example.t)
const years = example.refs.map((d) => d.slice(0, 4))
const yearList = `${years.slice(0, -1).join(', ')} and ${years[years.length - 1]}`
const CLOUDY = {
  label: 'Cloudy day',
  src: cloudy,
  alt: 'Satellite image of Madikeri, a hill town in forest, with white cloud and dark cloud shadow over large parts of it',
}
type StepId = 'radar' | 'fill' | 'dates' | 'clear'
/** what the divider uncovers beside the cloudy day */
const STEPS: (Thumb & { id: StepId; src: string; alt: string; say: string })[] = [
  {
    id: 'radar',
    label: 'Radar',
    src: radar,
    alt: 'Radar image of the same place in coarse violet and pink blocks: no cloud, the town brighter than the forest',
    say: 'Sentinel‑1 radar of about the same day. It passes through cloud and shows where the town, the forest and the open ground are, but coarsely.',
  },
  {
    id: 'fill',
    label: 'Fusion fill',
    src: fill,
    alt: 'The cloudy image with its gaps filled by the network: soft patches of green and brown where the cloud was',
    say: `Rebuilt by our network from the radar and the ground outside the white line. The broad pattern returns, the fine detail does not. A typical result: number ${example.rank} of ${example.pairs} real scenes by gain.`,
  },
  {
    id: 'dates',
    label: 'Multi-date fill', // a plain hyphen: on a small phone the name breaks at it
    src: dates,
    alt: 'The cloudy image with its gaps filled from other years: streets, houses and forest continue where the cloud was',
    say: `Rebuilt from clear images of ${yearList}, fitted to the ground outside the white line. What changed since then can be missed. A typical result: number ${example.rank_dates} of ${example.pairs} real scenes by gain.`,
  },
  {
    id: 'clear',
    label: 'Clear day',
    src: clear,
    alt: 'The same place on a clear day: the town in the middle, forest around it, a road winding down to the south-east',
    say: `The same place on ${fmtDate(example.t_ref)}, ${fmtGap(example.gap_days)}, without cloud. Both fills are scored against this image.`,
  },
]

const LONGEST = STEPS.reduce((a, s) => (s.say.length > a.length ? s.say : a), '')

function Hero({ navigate, nSites }: { navigate: Navigate; nSites: number | null }) {
  const [id, setId] = useState<StepId>('dates')
  const step = STEPS.find((s) => s.id === id)!
  const box = useRef<HTMLDivElement>(null)
  return (
    <section className="hero" aria-labelledby="hero-title">
      <div className="hero-copy">
        <h1 id="hero-title">Fill the gaps that clouds leave in satellite images</h1>
        <p>
          CRCD‑Net, a student research project, rebuilds the ground under a cloud from two sources: radar, which passes through cloud, and
          clear images of the same place on other dates.
        </p>
        <p>Take one of {nSites ?? 31} real sites, cover part of it with a cloud, and compare the fills with the true image.</p>
        <div className="hero-actions">
          <button type="button" className="btn primary large" onClick={() => navigate('explorer')}>
            Fill a cloud on a real site
          </button>
          <button type="button" className="link" onClick={() => navigate('results')}>
            See the scores
          </button>
        </div>
      </div>
      <div className="hero-mount">
        <div className="viewer">
          <Print
            className="hero-print"
            frame={box}
            strip={
              <>
                <b>Madikeri</b>
                {day}, {fmtPct(example.hidden)} hidden
              </>
            }
            scale={<PrintScale bounds={BOUNDS} />}
          >
            <Uncover left={CLOUDY} right={step} box={box} />
          </Print>
          <Thumbs items={STEPS} value={id} onChange={(x) => setId(x as StepId)} label="Beside the cloudy day" />
        </div>
        <div className="hero-say">
          <p aria-live="polite">{step.say}</p>
          <p aria-hidden>{LONGEST}</p>
        </div>
      </div>
    </section>
  )
}

/** The evidence: one chart of both fills under the same checks, read beside it. */
function Evidence({ navigate }: { navigate: Navigate }) {
  const { results, meta } = useData()
  const theme = useTheme()
  const rb = results.data?.robustness
  const md = results.data?.multidate
  const slots = SLOTS[theme]
  const rows = useMemo(
    () => [...homeDateRows(md).map((r) => ({ ...r, color: slots[4] })), ...homeRows(rb, md).map((r) => ({ ...r, color: slots[0] }))],
    [md, rb, slots],
  )
  const classifier = classifierFamily(meta.data?.checkpoints.classifier.default)
  const findings = useMemo(() => homeFindings(rb, md, classifier), [rb, md, classifier])
  return (
    <section className="page home-evidence" aria-labelledby="evidence">
      <div className="section-head">
        <div>
          <h2 id="evidence">How much each fill helps</h2>
          <p>
            Each point is how much closer a fill is to the true image than a plain Gaussian fill, which only spreads nearby pixels into the
            gap. Where the 95% interval crosses zero, the gain is not established.
          </p>
        </div>
      </div>
      <div className="evidence-cols">
        <div className="evidence-chart">
          {rows.length > 0 ? (
            <DotCIChart
              rows={rows}
              unit="dB"
              zeroLabel="same as the Gaussian fill"
              valueHead="Gain, dB"
              labelWidth={330}
              ariaLabel="Gain of the multi-date fill and of the fusion fill over the Gaussian fill in decibels of PSNR, with 95% intervals, for drawn clouds, real clouds and places drawn by lot, and for the fusion fill in unseen regions and with radar switched off"
            />
          ) : results.loading ? (
            <div className="skel" style={{ height: 376 }} />
          ) : (
            <p className="note">{results.error ? 'The saved evaluations did not load.' : 'No saved evaluation of these checks in logs/ yet.'}</p>
          )}
          <p className="note">
            Gain in PSNR on the hidden pixels of the validation sites{md?.real_more ? ', of training sites where a row says so' : ''}
            {md?.elsewhere ? ' and of places drawn by lot' : ''}. Fusion fill: first of three training runs, the range is over all three.{' '}
            <button type="button" className="link" onClick={() => navigate('results')}>
              Every run and every score
            </button>
          </p>
        </div>
        <dl className="findings">
          {findings.map((f) => (
            <div key={f.id}>
              <dt>{f.title}</dt>
              <dd>{keepUnits(f.text)}</dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  )
}

/** True once the element has come near the window: what it holds is not worth loading before. */
function useNear(ref: RefObject<HTMLElement | null>): boolean {
  const [near, setNear] = useState(false)
  useEffect(() => {
    const el = ref.current
    if (!el || near) return
    if (typeof IntersectionObserver === 'undefined') return setNear(true)
    const io = new IntersectionObserver(([e]) => e.isIntersecting && setNear(true), { rootMargin: '500px' })
    io.observe(el)
    return () => io.disconnect()
  }, [ref, near])
  return near
}

function Sites({ navigate, initialAoi }: { navigate: Navigate; initialAoi?: string }) {
  const { meta, aois } = useData()
  const list = useMemo(() => aois.data?.aois ?? [], [aois.data])
  const [picked, setPicked] = useState<string | undefined>(initialAoi)
  const site: Aoi | undefined = pickAoi(list, picked)
  const box = useRef<HTMLDivElement>(null)
  const near = useNear(box)
  const n = (s: Aoi['split']) => list.filter((a) => a.split === s).length
  const count = (s: Aoi['split']) => (aois.data ? n(s) : '…')
  const last = site?.dates[site.dates.length - 1]
  const several = (site?.dates.length ?? 0) >= 2
  const open = (page: 'explorer' | 'change' | 'provenance') => navigate(page, { aoi: site?.aoi })
  return (
    <section className="home-sites" aria-labelledby="sites" ref={box}>
      <div className="page">
        <div className="section-head">
          <div>
            <h2 id="sites">Choose a site</h2>
            <p>
              {aois.data && !n('val')
                ? 'The model trained on these. The scores come from the validation sites, whose scenes are not on this computer.'
                : 'The model trained on the hollow ones. The filled ones are the validation sites: it never trained on them, and the scores come from them.'}
            </p>
          </div>
        </div>
        <ErrorNote error={aois.error} onRetry={aois.reload} />
        <div className="sites-cols">
          <Print
            className="sites-map"
            credit={<BasemapCredit />}
            strip={
              <span className="sites-key">
                {count('val') !== 0 && (
                  <span className="split">
                    <i className="split-dot val" aria-hidden /> Validation, {count('val')}
                  </span>
                )}
                {count('train') !== 0 && (
                  <span className="split">
                    <i className="split-dot train" aria-hidden /> Training, {count('train')}
                  </span>
                )}
                {n('live') > 0 && (
                  <span className="split">
                    <i className="split-dot live" aria-hidden /> Pulled by you, outside the study
                  </span>
                )}
              </span>
            }
          >
            {near && (
              <Suspense fallback={null}>
                <GlobeMap flat aois={list} selected={site?.aoi} onSelect={setPicked} label="Map of the sites in India and the Gulf. The site list beside it opens the same sites." />
              </Suspense>
            )}
          </Print>
          <div className="sites-pick">
            {site && last ? (
              <>
                <label className="field">
                  <span className="field-label">Site</span>
                  <SiteSelect aois={list} value={site.aoi} onChange={setPicked} withheld={meta.data?.counts.test_withheld} />
                </label>
                <Print
                  className="sites-print"
                  strip={
                    <>
                      <b>{prettyAoi(site.aoi)}</b>
                      {fmtDate(last)}
                    </>
                  }
                  scale={site.bounds && <PrintScale bounds={site.bounds} />}
                >
                  <FadeImg key={site.aoi} src={layerUrl(site.aoi, last, 's2_rgb')} alt={`Sentinel‑2 image of ${prettyAoi(site.aoi)}, ${fmtDate(last)}`} lazy />
                </Print>
                <p className="sites-facts">
                  <SplitBadge split={site.split} />
                  <span>
                    {site.dates.length} date{several ? 's' : ''}, {fmtDate(site.dates[0]).slice(-4)} to {last.slice(0, 4)}
                  </span>
                </p>
                <div className="sites-actions">
                  <button type="button" className="btn primary" onClick={() => open('explorer')}>
                    Fill a cloud here
                  </button>
                  <button type="button" className="btn" disabled={!several} title={several ? undefined : 'This site has one date'} onClick={() => open('change')}>
                    Compare two dates
                  </button>
                  <button type="button" className="btn" disabled={!several} title={several ? undefined : 'This site has one date'} onClick={() => open('provenance')}>
                    Trace a change
                  </button>
                </div>
              </>
            ) : (
              aois.loading && <Spinner label="Loading the sites" />
            )}
            <p className="sites-else">
              Somewhere else?{' '}
              <button type="button" className="link" onClick={() => navigate('live')}>
                Pull images for any place on Earth
              </button>
            </p>
          </div>
        </div>
      </div>
    </section>
  )
}

export function Overview({ navigate, initialAoi }: { navigate: Navigate; initialAoi?: string }) {
  const { meta } = useData()
  const c = meta.data?.counts
  return (
    <>
      <Hero navigate={navigate} nSites={c ? c.train + c.val : null} />
      <Evidence navigate={navigate} />
      <Changed navigate={navigate} />
      <Sites navigate={navigate} initialAoi={initialAoi} />
    </>
  )
}
