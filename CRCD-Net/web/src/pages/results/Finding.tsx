import { TradePlot } from '../../components/charts'
import type { ProvMeasured } from '../../lib/api'
import { REFERENCE } from '../../lib/colors'
import { findingClaim, findingDots, findingReadings } from '../../lib/finding'
import { fmtPct, keepUnits } from '../../lib/format'
import { buildHash } from '../../lib/router'
import { useTheme } from '../../lib/theme'

/** How often the change reading of the Provenance page is right, and how much it finds. */
export function Finding({ m }: { m: ProvMeasured }) {
  const theme = useTheme()
  const methods = findingDots(m, REFERENCE[theme])
  const claim = findingClaim(m)
  if (!methods.length || !claim) return null
  const amber = m.bars.balanced.color
  return (
    <section className="section ruled" aria-labelledby="eval-change">
      <div className="section-head">
        <div>
          <h2 id="eval-change">Finding change</h2>
          <p className="claim">{keepUnits(claim)}</p>
          <p>
            The Provenance page weighs, for every pixel, “one land cover throughout” against “another one from some date on”. It was made after the study’s one test
            run, so these are validation scores only.
          </p>
        </div>
      </div>
      <TradePlot
        methods={methods}
        names={['Found: of all that changed, shown', 'Right: of what is shown, changed']}
        max={[0.6, 1]}
        floor={{ y: m.chance, label: `a guess, ${fmtPct(m.chance, 0)}` }}
        legend={[
          { shape: 'disc', color: amber, text: 'The change reading with all dates of a site, shown from 15, 30 or 50% likelihood on' },
          ...(m.two_dates ? [{ shape: 'diamond' as const, color: amber, text: 'The same with only the first and the last date' }] : []),
          { shape: 'disc', color: REFERENCE[theme], text: 'Simpler ways, for comparison' },
        ]}
        ariaLabel={`How much of the change each way finds, and how much of what it shows is right; mean of the ${m.sites_with_change} validation sites where something changed`}
      >
        <dl className="readings">
          {findingReadings(m).map((r) => (
            <div key={r.title}>
              <dt>{r.title}</dt>
              <dd>{keepUnits(r.text)}</dd>
            </div>
          ))}
        </dl>
        <p className="after-readings">
          <a className="link" href={buildHash('provenance', {})}>
            Read a site for change
          </a>
        </p>
      </TradePlot>
    </section>
  )
}
