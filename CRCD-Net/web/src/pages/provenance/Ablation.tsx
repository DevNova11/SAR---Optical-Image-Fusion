// How often the change reading is right, by kind of change too, and what each of its steps adds: as measured
// (docs/experiments.md sections V, X.3 and AB), nothing worked out here.
import { TableWrap } from '../../components/ui'
import type { ProvBarId, ProvKinds, ProvMeasured, ProvScore } from '../../lib/api'
import { fmtInt, fmtNum, fmtPct, fmtSigned, isNum, prettyAoi } from '../../lib/format'
import { BARS } from '../../lib/provenance'

const pct = (x: number | null) => fmtPct(x, 0)

/** Which kinds of change can be believed in a place the network does not know. */
export function KindTable({ kinds, bar }: { kinds: ProvKinds; bar: ProvBarId }) {
  const from = BARS.find((b) => b.id === bar)!.from
  const cell = ({ share, sites }: { share: number | null; sites: number }) => (
    <td className="num">
      {pct(share)}
      {sites > 0 && <small>{sites === 1 ? '1 site' : `${sites} sites`}</small>}
    </td>
  )
  const rows = kinds.rows.filter((k) => k.bars[bar].right.sites || k.bars[bar].found.sites)
  return (
    <TableWrap>
      <table className="table">
        <caption>By kind of change, at {fmtPct(from, 0)} or more, in regions new to the networks</caption>
        <thead>
          <tr>
            <th>Kind</th>
            <th className="num">Right</th>
            <th className="num">Found</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((k) => (
            <tr key={k.id}>
              <th scope="row">{k.label}</th>
              {cell(k.bars[bar].right)}
              {cell(k.bars[bar].found)}
            </tr>
          ))}
        </tbody>
      </table>
    </TableWrap>
  )
}

export function HowRight({ m, bar }: { m: ProvMeasured; bar: ProvBarId }) {
  const timed = BARS.some((b) => isNum(m.bars[b.id].same_date)) // with two dates there is only one possible first date
  const row = (name: string, s: ProvScore, on = false) => (
    <tr key={name} className={on ? 'best' : undefined}>
      <th scope="row">{name}</th>
      <td className="num">{fmtPct(s.share_of_site, 1)}</td>
      <td className="num">{pct(s.right)}</td>
      <td className="num">{pct(s.found)}</td>
      <td className="num">{fmtInt(s.hotspots)}</td>
      <td className="num">{pct(s.held)}</td>
      {timed && <td className="num">{pct(s.same_date)}</td>}
    </tr>
  )
  const from = BARS.find((b) => b.id === bar)!.from
  // the two lowest bins say the same thing: next to nothing changed there
  const said = m.said_and_true.filter((x) => isNum(x.changed))
  return (
    <div className="stack gap-24">
      <p className="note">
        Judged against Dynamic World’s maps, only where it is sure on both dates. Its labels flicker, so part of what counts as a change here is none on the ground. This
        reading was made after the study’s one test run and was never scored on the test sites.
      </p>
      <TableWrap>
        <table className="table">
          <caption>
            Mean of {m.sites} validation sites, read with {timed ? 'all their dates' : 'only their first and last date'}; right and
            found, of the {m.sites_with_change} where something changed. Right: of what is shown, the share that changed on Dynamic World’s maps too. Found: of all that changed
            there, the share shown.
          </caption>
          <thead>
            <tr>
              <th>Likelihood</th>
              <th className="num">Of the site</th>
              <th className="num">Right</th>
              <th className="num">Found</th>
              <th className="num">Hotspots a site</th>
              <th className="num">Hold up</th>
              {timed && <th className="num">Same date</th>}
            </tr>
          </thead>
          <tbody>
            {BARS.map((b) => row(`${fmtPct(b.from, 0)} or more`, m.bars[b.id], b.id === bar))}
            {row('None: the hand‑set rules used before', m.rules)}
          </tbody>
        </table>
      </TableWrap>
      <p className="note">
        A hotspot holds up when at least half of its pixels that can be judged changed.
        {timed && ' Same date: where Dynamic World sees exactly one change, how often both name the same first date.'}
      </p>
      <div className="measured">
        {m.kinds && <KindTable kinds={m.kinds} bar={bar} />}
        <TableWrap>
          <table className="table">
            <caption>Site by site, at {fmtPct(from, 0)} or more. Changed: the share of the site that did</caption>
            <thead>
              <tr>
                <th>Site</th>
                <th className="num">Changed</th>
                <th className="num">Right</th>
                <th className="num">Found</th>
              </tr>
            </thead>
            <tbody>
              {m.places.map((p) => (
                <tr key={p.aoi}>
                  <th scope="row">{prettyAoi(p.aoi)}</th>
                  <td className="num">{fmtPct(p.changed, 1)}</td>
                  <td className="num">{pct(p[bar].right)}</td>
                  <td className="num">{pct(p[bar].found)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </TableWrap>
        <TableWrap>
          <table className="table bars">
            <caption>The likelihood can be read as one: what it said, and how much of that had changed</caption>
            <thead>
              <tr>
                <th>It said</th>
                <th colSpan={2}>Had changed</th>
              </tr>
            </thead>
            <tbody>
              {said.map((x, i) => (
                <tr key={x.from}>
                  <th scope="row">{i === 0 ? `under ${pct(said[1].from)}` : i === said.length - 1 ? `over ${pct(x.from)}` : `${100 * x.from} to ${pct(said[i + 1].from)}`}</th>
                  <td className="bar" aria-hidden>
                    <i style={{ width: `${100 * x.changed!}%` }} />
                  </td>
                  <td className="num">{pct(x.changed)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </TableWrap>
      </div>
      {m.kinds && (
        <p className="note">
          By kind of change: the {m.kinds.sites} training sites, each read by networks trained without its region. Means of the sites with at least{' '}
          {fmtNum(m.kinds.least / 100, 0)}
          {'\u00a0'}ha of a kind; the small print counts them.
        </p>
      )}
    </div>
  )
}

/** Which claim tests a step against the one before it. */
const TESTS: Record<string, string> = { story: 'ap_dates', near: 'ap_near', full: 'ap_images' }

export function Steps({ m }: { m: ProvMeasured }) {
  const claim = (id: string | undefined) => m.claims.find((c) => c.id === id)
  const told = (id: string) => {
    const c = claim(id)
    return c ? `${fmtSigned(c.mean_diff, 3)} (${c.verdict})` : '—'
  }
  const step = (id: string) => {
    const c = claim(TESTS[id])
    return c ? (
      <>
        {fmtSigned(c.mean_diff, 3)}
        <small>{c.verdict}</small>
      </>
    ) : null
  }
  return (
    <div className="stack gap-16">
      <TableWrap>
        <table className="table bars steps">
          <caption>
            Average precision says how well the pixels are put in order of likelihood: 1 is perfect, a guess gets {fmtNum(m.chance, 2)}. Mean of the {m.sites_with_change} validation
            sites where something changed.
          </caption>
          <thead>
            <tr>
              <th>Step</th>
              <th colSpan={2}>Average precision</th>
              <th className="num">Against the step before</th>
              <th className="num">Right when a quarter is found</th>
            </tr>
          </thead>
          <tbody>
            {m.steps.map((s) => (
              <tr key={s.id}>
                <th scope="row">
                  {s.name}
                  <small>{s.what}</small>
                </th>
                <td className="bar" aria-hidden>
                  {isNum(s.ap) && <i style={{ width: `${100 * s.ap}%` }} />}
                </td>
                <td className="num">{fmtNum(s.ap, 3)}</td>
                <td className="num">{step(s.id)}</td>
                <td className="num">{pct(s.right_at_a_quarter)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </TableWrap>
      {claim('ap_rules') && claim('ap_maps') && (
        <p className="note">
          All steps together against the rules: {told('ap_rules')}. Against two trained maps: {told('ap_maps')}. “Real” and “noise” follow the study’s rule for its other
          comparisons. Reading all dates does not find more change; it is there for the date.
        </p>
      )}
    </div>
  )
}
