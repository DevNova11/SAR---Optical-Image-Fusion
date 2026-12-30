import change from '../../assets/home/change.json'
import { PrintScale } from '../../components/Print'
import { api, type Bounds, type ProvMeasured } from '../../lib/api'
import { useAsync } from '../../lib/data'
import { fmtDate, fmtPct, isNum, prettyAoi, uncapital } from '../../lib/format'
import { fmtHa } from '../../lib/provenance'
import type { Navigate } from '../../lib/router'

/* A real change, picked by rule (tools/make_home_example.py): the first hotspot that Provenance lists for the site on the
   first screen, cut out of every date. Each line is drawn from the first date that shows its change. */
const PICTURES = import.meta.glob<string>('../../assets/home/change_*.webp', { eager: true, query: '?url', import: 'default' })
const picture = (date: string) => PICTURES[`../../assets/home/change_${date}.webp`]
const first = change.spots[0]

/** What the validation sites say about it, from the saved run; without one the sentence is left out. */
export function howOften(m: ProvMeasured | null | undefined): string | null {
  const [b, r] = [m?.bars.balanced, m?.rules]
  if (!b || !r || !isNum(b.right) || !isNum(b.found) || !isNum(r.right)) return null
  return `On the validation sites ${fmtPct(b.right, 0)} of the marked ground changed on Dynamic World’s maps too, against ${fmtPct(r.right, 0)} with hand‑set rules. Most change is still missed: it marks ${fmtPct(b.found, 0)} of it.`
}

export function Changed({ navigate }: { navigate: Navigate }) {
  const measured = useAsync((s) => api.provenanceMeasured(s), [], 'prov-measured').data
  const often = howOften(measured)
  const last = change.dates.length - 1
  return (
    <section className="home-change" aria-labelledby="changed">
      <div className="page">
        <div className="section-head">
          <div>
            <h2 id="changed">What changed, and since when</h2>
            <p>From two or more dates of a place, CRCD‑Net marks the ground whose land cover changed and names the first date that shows it.</p>
          </div>
        </div>
        <figure className="print contact">
          <ol>
            {change.dates.map((d, k) => (
              <li key={d}>
                <div className="print-frame">
                  <img src={picture(d)} alt={ALT[k]} width={change.side} height={change.side} loading="lazy" decoding="async" />
                  <svg viewBox={`0 0 ${change.side} ${change.side}`} aria-hidden>
                    {change.spots
                      .filter((s) => s.step <= k)
                      .map((s) => (
                        <g key={s.rank}>
                          <path d={s.path} className="under" />
                          <path d={s.path} />
                        </g>
                      ))}
                  </svg>
                </div>
                <p>
                  <b>{fmtDate(d)}</b>
                  {k === first.step ? `Read as ${uncapital(first.classes[k])} for the first time` : `Read as ${uncapital(first.classes[k])}`}
                </p>
                {k === last && <PrintScale bounds={change.bounds as Bounds} />}
              </li>
            ))}
          </ol>
        </figure>
        <div className="change-say">
          <p>
            The amber line holds what changed here: {fmtHa(first.hectares)} at the edge of {prettyAoi(change.aoi).split(' ')[0]}, from {uncapital(first.from)} to{' '}
            {uncapital(first.to)}, {fmtPct(first.likelihood, 0)} likely. {SEEN}
          </p>
          <div>
            {often && <p>{often}</p>}
            <p className="change-links">
              <button type="button" className="btn" onClick={() => navigate('provenance', { aoi: change.aoi })}>
                Trace the changes of this site
              </button>
            </p>
          </div>
        </div>
      </div>
    </section>
  )
}

/* Written by eye from the pictures: they hold for this crop only (Changed.test.tsx fails when another one is made). */
export const ALT = [
  'A bare slope between a hill town and forest, with one track across it',
  'The same slope with roads laid out over its upper half',
  'The roads on the slope are paved and bright, and buildings stand beside them',
  'The upper roads as before, and the ground below them now cleared and divided too',
]
export const SEEN =
  'Dynamic World’s own maps show no change there, although the pictures do. Two things are off: the slope was partly bare in 2018 already, and the ground cleared below it by 2024 is missed.'
