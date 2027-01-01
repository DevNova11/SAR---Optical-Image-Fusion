import type { ReactNode } from 'react'
import { DotCIChart, PairPlot, type DotRow, type PairDot } from '../../components/charts'
import { TableWrap } from '../../components/ui'
import type { Multidate as Scores } from '../../lib/api'
import { classifierName } from '../../lib/checkpoints'
import { REFERENCE, SLOTS } from '../../lib/colors'
import { useData } from '../../lib/data'
import { capital, fmtDate, fmtNum, isNum, keepUnits, levelLabel, prettyAoi } from '../../lib/format'
import {
  classifierFamily,
  cloudyReading,
  elsewhereClaim,
  elsewhereReadings,
  elsewhereRows,
  expectDots,
  expectReadings,
  mapRows,
  MULTIDATE,
  multidateBorder,
  multidateClaim,
  multidateMap,
  multidateReadings,
  partRows,
  realClaim,
  realReadings,
  realRows,
  sameDaysClaim,
  sameDaysReadings,
  sameDaysRows,
  STUDY,
  updatedClaim,
  updatedReadings,
  updatedRows,
} from '../../lib/multidate'
import { useTheme } from '../../lib/theme'

/** The fill made after the study, from the other clear dates of a site: what it gains and what that rests on. */
export function MultidateSection({ md, level, classifier, controls }: { md: Scores; level: string; classifier: string; controls: ReactNode }) {
  const theme = useTheme()
  const magenta = SLOTS[theme][4]
  const rows: DotRow[] = partRows(md, level).map((r) => ({
    id: r.id,
    label: r.label,
    sub: r.sub,
    value: r.gain.value,
    ci: r.gain.ci && isNum(r.gain.ci[0]) && isNum(r.gain.ci[1]) ? [r.gain.ci[0], r.gain.ci[1]] : null,
    color: r.id === STUDY ? SLOTS[theme][0] : r.id === 'nearest' ? REFERENCE[theme] : magenta,
    tip: [
      ['PSNR', `${fmtNum(r.psnr)} dB`],
      ['Scenes that gain', isNum(r.scenes) ? `${r.scenes} of ${r.of}` : '—'],
      ['Sites that gain', `${r.gain.sites_ahead} of ${r.gain.n_sites}`],
    ],
  }))
  const claim = multidateClaim(md, level, levelLabel(level))
  const border = multidateBorder(md, level)
  const past = rows.some((r) => r.id === 'regression_past')
  const cloudy = cloudyReading(md)
  return (
    <section className="section ruled" aria-labelledby="eval-dates">
      <div className="section-head">
        <div>
          <h2 id="eval-dates">With other clear dates</h2>
          {claim && <p className="claim">{keepUnits(claim)}</p>}
          <p>
            It takes the same place on its other clear dates and fits them to the ground still visible on the cloudy day. It was made after
            the study’s one test run, so it has no test score. The validation sites come first{md.elsewhere ? ', then places drawn by lot' : ''}.
          </p>
        </div>
      </div>
      <div className="controls">{controls}</div>
      <div className="eval-hard">
        <div>
          <DotCIChart
            rows={rows}
            zeroLabel="same as the Gaussian fill"
            unit="dB"
            valueHead="Gain, dB"
            labelWidth={300}
            ariaLabel={`Gain in PSNR over the Gaussian fill, ${levelLabel(level)}, for the multi-date fill, parts of it, and the study's fill, with 95% intervals over sites`}
          />
          <p className="note eval-note">
            Mean gain in PSNR on the hidden pixels, with the 95% interval over the {partRows(md, level).find((r) => r.id === MULTIDATE)?.gain.n_sites ?? 6} sites.
            {past && ' A site’s first scene has no earlier date, so that row has fewer scenes.'} {border}
          </p>
        </div>
        <dl className="readings">
          {multidateReadings(md, level, classifier).map((r) => (
            <div key={r.id}>
              <dt>{r.title}</dt>
              <dd>{keepUnits(r.text)}</dd>
            </div>
          ))}
          <div>
            <dt>{cloudy.title}</dt>
            <dd>{keepUnits(cloudy.text)}</dd>
          </div>
        </dl>
      </div>
      <RealClouds md={md} color={magenta} study={SLOTS[theme][0]} />
      <Elsewhere md={md} color={magenta} study={SLOTS[theme][0]} />
      <SameDays md={md} color={magenta} rest={REFERENCE[theme]} />
      <OwnEstimate md={md} level={level} color={magenta} />
    </section>
  )
}

/** The fill under clouds that were really there, at the validation sites and at the training sites fetched for this check. */
function RealClouds({ md, color, study }: { md: Scores; color: string; study: string }) {
  const claim = realClaim(md)
  const rows = realRows(md)
  if (!claim || !rows.length) return null
  return (
    <div className="eval-own">
      <h3>Under real clouds</h3>
      <p className="note">
        The clouds above are drawn on clear images, these are real. {keepUnits(claim)} The fill is fitted inside each scene. Only its
        settings were chosen at the training sites, under drawn clouds.
      </p>
      <div className="eval-hard">
        <DotCIChart
          rows={rows.map((r) => ({
            id: r.id,
            label: r.label,
            sub: r.sub,
            value: r.gain.value,
            ci: r.gain.ci && isNum(r.gain.ci[0]) && isNum(r.gain.ci[1]) ? [r.gain.ci[0], r.gain.ci[1]] : null,
            color: r.id === STUDY ? study : color,
            tip: [
              ...(isNum(r.ahead) ? [['Scenes that gain', `${r.ahead} of ${r.gain.n}`] as [string, string]] : []),
              ['Sites that gain', `${r.gain.sites_ahead} of ${r.gain.n_sites}`],
            ],
          }))}
          zeroLabel="same as the Gaussian fill"
          unit="dB"
          valueHead="Gain, dB"
          labelWidth={270}
          ariaLabel="Gain in PSNR over the Gaussian fill under real clouds, for the multi-date fill at the validation sites and at the training sites, there also with earlier dates only, and for the study's fill at the training sites, with 95% intervals over sites"
        />
        <dl className="readings">
          {realReadings(md).map((r) => (
            <div key={r.title}>
              <dt>{r.title}</dt>
              <dd>{keepUnits(r.text)}</dd>
            </div>
          ))}
        </dl>
      </div>
    </div>
  )
}

/** The same fills at places drawn by lot, which no network has seen: what somebody who draws an area of their own can expect. */
function Elsewhere({ md, color, study }: { md: Scores; color: string; study: string }) {
  const claim = elsewhereClaim(md)
  const rows = elsewhereRows(md)
  if (!claim || !rows.length) return null
  return (
    <div className="eval-own">
      <h3>At places nobody chose</h3>
      <p className="note">
        The sites of the study were picked by hand. These squares of 4.4 km in South Asia and Arabia were drawn by lot, and no network had
        seen them when this was measured. {keepUnits(claim)}
      </p>
      <div className="eval-hard">
        <DotCIChart
          rows={rows.map((r) => ({
            id: r.id,
            label: r.label,
            sub: r.sub,
            value: r.gain.value,
            ci: r.gain.ci && isNum(r.gain.ci[0]) && isNum(r.gain.ci[1]) ? [r.gain.ci[0], r.gain.ci[1]] : null,
            color: r.id === STUDY ? study : color,
            tip: [
              ['Scenes that gain', `${r.gain.scenes_ahead} of ${r.gain.n}`],
              ['Places that gain', `${r.gain.sites_ahead} of ${r.gain.n_sites}`],
            ],
          }))}
          zeroLabel="same as the Gaussian fill"
          unit="dB"
          valueHead="Gain, dB"
          labelWidth={250}
          ariaLabel="Gain in PSNR over the Gaussian fill at 25% cloud on places drawn by lot, for the multi-date fill and the study's fill, and for the multi-date fill by the main land cover of the place, with 95% intervals over places"
        />
        <dl className="readings">
          {elsewhereReadings(md).map((r) => (
            <div key={r.title}>
              <dt>{r.title}</dt>
              <dd>{keepUnits(r.text)}</dd>
            </div>
          ))}
        </dl>
      </div>
    </div>
  )
}

/** One more image, taken a few days from the day itself: what it is worth, and how fast that fades with the days between. */
function SameDays({ md, color, rest }: { md: Scores; color: string; rest: string }) {
  const claim = sameDaysClaim(md)
  if (!claim) return null
  return (
    <div className="eval-own">
      <h3>An image from the same days helps most</h3>
      <p className="note">
        The dates above are at least three months away. {keepUnits(claim)} So the search for the newest cloudy image, on the page Any area, brings
        such images along.
      </p>
      <div className="eval-hard">
        <DotCIChart
          rows={sameDaysRows(md).map((r) => ({
            id: r.id,
            label: capital(r.label),
            sub: r.sub,
            value: r.gain.value,
            ci: r.gain.ci && isNum(r.gain.ci[0]) && isNum(r.gain.ci[1]) ? [r.gain.ci[0], r.gain.ci[1]] : null,
            color: r.near ? color : rest,
            tip: [['Pairs that gain', `${r.ahead} of ${r.pairs}`]],
          }))}
          zeroLabel="same as without it"
          unit="dB"
          valueHead="Gain, dB"
          labelWidth={220}
          ariaLabel="Gain in PSNR of the multi-date fill from one more image, on the hidden ground that image shows, by how far away it was taken, with 95% intervals over sites"
        />
        <dl className="readings">
          {sameDaysReadings(md).map((r) => (
            <div key={r.title}>
              <dt>{r.title}</dt>
              <dd>{keepUnits(r.text)}</dd>
            </div>
          ))}
        </dl>
      </div>
    </div>
  )
}

/** Whether the PSNR the fill foretells itself can be trusted: every scene, foretold against measured. */
function OwnEstimate({ md, level, color }: { md: Scores; level: string; color: string }) {
  const readings = expectReadings(md, level, levelLabel(level))
  const { drawn, real, domain, margin } = expectDots(md, level)
  if (!readings.length || !drawn.length || !isNum(margin)) return null
  const dot = (s: (typeof drawn)[number], ring: boolean): PairDot => ({
    id: `${ring ? 'real' : 'drawn'} ${s.aoi} ${s.date}`,
    x: s.expected,
    y: s.measured,
    ring,
    name: `${prettyAoi(s.aoi)}, ${fmtDate(s.date)}`,
  })
  return (
    <div className="eval-own">
      <h3>It says how close it comes</h3>
      <p className="note">
        The better it matches the ground that is still visible, the closer it comes under the cloud. That gives an estimate where no true
        image exists.
      </p>
      <PairPlot
        dots={[...drawn.map((s) => dot(s, false)), ...real.map((s) => dot(s, true))]}
        domain={domain}
        margin={margin}
        color={color}
        names={['Expected PSNR', 'Measured PSNR']}
        unit="dB"
        legend={{
          disc: `${drawn.length} scenes with a drawn cloud, ${levelLabel(level).replace(' cloud', '')}`,
          ring: `${real.length} scenes with a real cloud, measured against another day’s image`,
          band: `the two within ${fmtNum(margin, 1)} dB of each other`,
        }}
        ariaLabel="Expected against measured PSNR of the multi-date fill, one dot per scene"
      >
        <dl className="readings">
          {readings.map((r) => (
            <div key={r.title}>
              <dt>{r.title}</dt>
              <dd>{keepUnits(r.text)}</dd>
            </div>
          ))}
        </dl>
      </PairPlot>
    </div>
  )
}

/** The land-cover map that starts from Dynamic World's maps of other dates, beside our own maps of the same hidden ground. */
export function UpdatedMapSection({ md }: { md: Scores }) {
  const rows = updatedRows(md)
  if (!rows.length) return null
  const cols = (
    [
      ['low', '25% cloud'],
      ['high', '60% cloud'],
      ['real', 'Real clouds'],
      ['past', '25%, earlier dates only'],
    ] as const
  ).filter(([k]) => rows.some((r) => isNum(r.miou[k])))
  // the true image is what no method has: it is a mark to measure against, never the best way
  const best = (k: (typeof cols)[number][0]) => Math.max(...rows.filter((r) => r.id !== 'true').map((r) => r.miou[k] ?? -1))
  return (
    <section className="section ruled" aria-labelledby="eval-old">
      <div className="section-head">
        <div>
          <h2 id="eval-old">Starting from maps of other dates</h2>
          <p className="claim">{keepUnits(updatedClaim(md) ?? '')}</p>
          <p>
            Dynamic World has mapped these sites on other dates too. The updated map takes those maps and lets today’s radar and the filled
            image correct them. It was also made after the study, and its scores are validation scores.
          </p>
        </div>
      </div>
      <div className="eval-hard">
        <div>
          <TableWrap>
            <table className="table">
              <caption>mIoU agreement with today’s Dynamic World map on the hidden pixels. The best way is in bold.</caption>
              <thead>
                <tr>
                  <th>Map of the hidden ground</th>
                  {cols.map(([k, name]) => (
                    <th key={k} className="num">
                      {name}
                    </th>
                  ))}
                </tr>
              </thead>
              {[...new Set(rows.map((r) => r.group))].map((group) => (
                <tbody key={group}>
                  <tr className="group">
                    <th scope="rowgroup" colSpan={cols.length + 1}>
                      <span>{group === 'old' ? 'From Dynamic World’s maps of other dates' : 'From our land‑cover classifier'}</span>
                    </th>
                  </tr>
                  {rows
                    .filter((r) => r.group === group)
                    .map((r) => (
                      <tr key={r.id}>
                        <th scope="row">
                          {r.label}
                          {r.sub && <small>{r.sub}</small>}
                        </th>
                        {cols.map(([k]) => (
                          <td key={k} className="num">
                            {r.miou[k] !== null && r.id !== 'true' && r.miou[k] === best(k) ? <b>{fmtNum(r.miou[k], 3)}</b> : fmtNum(r.miou[k], 3)}
                          </td>
                        ))}
                      </tr>
                    ))}
                </tbody>
              ))}
            </table>
          </TableWrap>
        </div>
        <dl className="readings">
          {updatedReadings(md).map((r) => (
            <div key={r.id}>
              <dt>{r.title}</dt>
              <dd>{keepUnits(r.text)}</dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  )
}

const WAY: Record<string, string> = { true: 'True image', regression: 'Multi‑date fill', nofill: 'No fill', gaussian: 'Gaussian fill' }

/** The land-cover map after the multi-date fill, for every classifier it was scored with. */
export function MultidateMap({ md, level, classifier, children }: { md: Scores; level: string; classifier: string; children?: ReactNode }) {
  const about = useData().results.data?.study
  const own = classifierFamily(about?.classifier)
  const fams = Object.keys(md.landcover?.[level] ?? {})
  if (!fams.length) return null
  const ids = Object.keys(WAY).filter((id) => fams.some((f) => mapRows(md, level, f).some((r) => r.id === id)))
  const claim = multidateMap(md, level, levelLabel(level), classifier)
  return (
    <div className="stack gap-12">
      {claim && <p>{keepUnits(claim)}</p>}
      <TableWrap>
        <table className="table">
          <caption>mIoU agreement with Dynamic World on the hidden pixels at {levelLabel(level)}, mean over training runs.</caption>
          <thead>
            <tr>
              <th>Classifier</th>
              {ids.map((id) => (
                <th key={id} className="num">
                  {WAY[id]}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {fams.map((f) => (
              <tr key={f}>
                <th scope="row">
                  {capital(classifierName(about?.classifiers, f) ?? f)}
                  {(f === classifier || f === own) && <small>{f === classifier ? 'used in the Explorer' : 'the study’s'}</small>}
                </th>
                {ids.map((id) => (
                  <td key={id} className="num">
                    {fmtNum(mapRows(md, level, f).find((r) => r.id === id)?.miou, 3)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </TableWrap>
      {children}
    </div>
  )
}
