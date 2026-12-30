import { Download } from 'lucide-react'
import type { CSSProperties, ReactNode } from 'react'
import { CompositionBars, GroupedBars } from '../../components/charts'
import { FadeImg } from '../../components/ImageTile'
import { ClassLegend, Disclosure, TableWrap } from '../../components/ui'
import { layerUrl, realLayerUrl, type CompareResult, type MethodResult } from '../../lib/api'
import { checkpointName } from '../../lib/checkpoints'
import { useData } from '../../lib/data'
import { capital, daysBetween, fmtDate, fmtFar, fmtGap, fmtNum, fmtPct, fmtSeconds } from '../../lib/format'
import { useKeyedOut } from '../../lib/keyout'
import { madeFrom } from '../../lib/layers'
import { rankMethods, shortMethod, sureClaim, unscored } from '../../lib/takeaway'
import { METHOD_ORDER } from './Setup'

/** One small print of the sheet; pressing it puts the picture in the large print above. */
function Cell({ src, label, id, shown, onShow, pixels, checks, none = 'not made' }: { src?: string | null; label: string; id: string; shown: string; onShow: (id: string) => void; pixels?: boolean; checks?: boolean; none?: string }) {
  if (!src) return <span className="sheet-none">{none}</span>
  return (
    <button type="button" className="sheet-cell" aria-pressed={shown === id} title="Show it large" onClick={() => onShow(id)}>
      <span className={`tile-img${checks ? ' checks' : ''}`}>
        <FadeImg src={src} alt={label} pixels={pixels} lazy />
      </span>
    </button>
  )
}

/** An agreement map with the pixels outside the cloud, which are not scored, made see-through. */
function Agreement({ r, ...rest }: { r: MethodResult; shown: string; onShow: (id: string) => void }) {
  const src = useKeyedOut(r.images.agreement)
  return (
    <Cell
      src={src}
      id={`cmp:agree:${r.method}`}
      label={`${shortMethod(r.method)}: green agrees with Dynamic World, red disagrees`}
      pixels
      checks
      {...rest}
    />
  )
}

/** The key of a doubt map. On the map itself it carries its title; in the sheet a heading stands over it. */
export function DoubtLegend({ steps, titled }: { steps: { label: string; color: string }[]; titled?: boolean }) {
  return (
    <>
      {titled && (
        <b className="map-key-title" aria-hidden>
          Chance it is wrong
        </b>
      )}
      <ClassLegend label="Chance that the class is wrong" classes={steps.map((s) => ({ name: s.label, color: s.color }))} />
    </>
  )
}

/** Everything one run made, as a contact sheet: a column per method beside the reference, a row per product. Without a
 *  reference the cloudy image stands there, and the clearest image of the same days, if one was used. */
export function SideBySide({ result, colors, shown, onShow }: { result: CompareResult; colors: Record<string, string>; shown: string; onShow: (id: string) => void }) {
  const { meta } = useData()
  const classes = meta.data?.classes ?? []
  const ok = METHOD_ORDER.flatMap((id) => result.methods.filter((m) => m.method === id && m.status === 'ok'))
  const real = result.mode === 'real' ? result.real : undefined
  const blind = unscored(result)
  const { aoi, date } = result.settings
  const near = blind ? real?.near?.[0] : undefined
  const agrees = ok.some((r) => r.images.agreement)
  const doubts = ok.filter((r) => r.images.doubt)
  const sure = doubts.length ? sureClaim(doubts[0]) : null
  const cell = { shown, onShow }
  const head = (name: string, color?: string, note?: ReactNode) => (
    <th scope="col">
      <span className="series">
        {color && <i className="swatch round" style={{ background: color }} aria-hidden />}
        {name}
      </span>
      {note && <small>{note}</small>}
    </th>
  )
  return (
    <section className="section ruled" aria-labelledby="side-by-side">
      <div className="section-head">
        <div>
          <h2 id="side-by-side">Side by side</h2>
          <p>
            <span className="off-paper">Choose any picture to see it large. </span>The cloud is outlined in white.
          </p>
        </div>
        <a className="btn small" href={`/api/web/compare/${result.key}/download.zip`} download>
          <Download size={16} strokeWidth={2.2} aria-hidden />
          {result.geotiffs?.length ? 'Download images, scores and GeoTIFFs' : 'Download images and scores'}
        </a>
      </div>
      <Notices result={result} />
      <div className="sheet">
        <div className="table-wrap">
          <table className="sheet-table" style={{ '--cols': 1 + (near ? 1 : 0) + ok.length } as CSSProperties}>
            <thead>
              <tr>
                <td />
                {blind
                  ? head('Cloudy image', undefined, fmtDate(date))
                  : head('Reference', undefined, real?.t_ref ? `${fmtDate(real.t_ref)}, ${fmtGap(real.gap_days)}` : 'never shown to the methods')}
                {near && head(capital(fmtGap(daysBetween(date, near.t))), undefined, fmtDate(near.t))}
                {ok.map((r) => (
                  <th scope="col" key={r.method}>
                    <span className="series">
                      <i className="swatch round" style={{ background: colors[r.method] }} aria-hidden />
                      {shortMethod(r.method)}
                    </span>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                <th scope="row">Image</th>
                <td>
                  {blind ? (
                    <Cell src={result.reference.input_cloudy} id="cmp:cloud" label="The cloudy image" {...cell} />
                  ) : (
                    <Cell src={result.reference.true_optical} id="cmp:true" label={real ? 'The clear image' : 'The true image without cloud'} {...cell} />
                  )}
                </td>
                {near && (
                  <td>
                    <Cell src={realLayerUrl(aoi, date, `near-${near.t}`)} id={`real:near-${near.t}`} label={`The image of ${fmtDate(near.t)}, which the multi‑date fill was given`} {...cell} />
                  </td>
                )}
                {ok.map((r) => (
                  <td key={r.method}>
                    {r.images.filled ? (
                      <Cell src={r.images.filled} id={`cmp:fill:${r.method}`} label={`${shortMethod(r.method)}: the filled image`} {...cell} />
                    ) : r.method === 'updated' ? (
                      <span className="sheet-none">only a map</span>
                    ) : (
                      <Cell src={result.reference.input_cloudy} id="cmp:cloud" label="Not filled: the cloudy image the classifier reads" {...cell} />
                    )}
                  </td>
                ))}
              </tr>
              <tr>
                <th scope="row">Land cover</th>
                <td>
                  {result.reference.labels ? (
                    <Cell src={result.reference.labels} id={real ? 'real:labels' : 'dw_labels'} label="Dynamic World labels" pixels checks {...cell} />
                  ) : (
                    <span className="sheet-none">no labels for this date</span>
                  )}
                </td>
                {near && (
                  <td>
                    <span className="sheet-none">not mapped</span>
                  </td>
                )}
                {ok.map((r) => (
                  <td key={r.method}>
                    <Cell src={r.images.landcover} id={`cmp:lc:${r.method}`} label={`${shortMethod(r.method)}: land-cover map`} pixels checks {...cell} />
                  </td>
                ))}
              </tr>
              {agrees && (
                <tr>
                  <th scope="row">
                    Agreement
                    <small>with Dynamic World, under the cloud</small>
                  </th>
                  <td>
                    <span className="sheet-none">&nbsp;</span>
                  </td>
                  {ok.map((r) => (
                    <td key={r.method}>
                      <Agreement r={r} {...cell} />
                    </td>
                  ))}
                </tr>
              )}
              {doubts.length > 0 && (
                <tr>
                  <th scope="row">
                    Doubt
                    <small>where the map may be wrong</small>
                  </th>
                  <td>
                    <span className="sheet-none">&nbsp;</span>
                  </td>
                  {near && (
                    <td>
                      <span className="sheet-none">&nbsp;</span>
                    </td>
                  )}
                  {ok.map((r) => (
                    <td key={r.method}>
                      <Cell src={r.images.doubt} id={`cmp:doubt:${r.method}`} label={`${shortMethod(r.method)}: darker where its land cover is likelier to be wrong`} none="no estimate" pixels checks {...cell} />
                    </td>
                  ))}
                </tr>
              )}
            </tbody>
          </table>
        </div>
        <div className="sheet-key">
          <h3>Land cover</h3>
          <ClassLegend classes={classes} blank="No data, or no confident label" />
          {agrees && (
            <>
              <h3>Agreement</h3>
              <ul className="legend">
                <li>
                  <i className="swatch" style={{ background: '#33bf59' }} aria-hidden /> Agrees
                </li>
                <li>
                  <i className="swatch" style={{ background: '#d93333' }} aria-hidden /> Disagrees
                </li>
                <li>
                  <i className="swatch blank" aria-hidden /> Not scored
                </li>
              </ul>
            </>
          )}
          {doubts.length > 0 && (
            <>
              <h3>Chance that the class is wrong</h3>
              <div className="stack gap-8">
                <DoubtLegend steps={meta.data?.doubt ?? []} />
                {sure && <p className="note">{sure}</p>}
                {doubts.length < ok.length && <p className="note">No estimate is drawn where it did not hold up on the validation sites.</p>}
              </div>
            </>
          )}
        </div>
      </div>
      <MadeFrom result={result} {...cell} />
      <Details result={result} colors={colors} />
    </section>
  )
}

/** The images behind the multi-date fill, oldest first, those of the same days among them. Shown large, a date stands
 *  against the fill, so one can see what came from where. */
function MadeFrom({ result, shown, onShow }: { result: CompareResult; shown: string; onShow: (id: string) => void }) {
  const { aoi, date } = result.settings
  const { near, far } = madeFrom(result)
  const prints = [
    ...near.map((d) => ({ d, id: `real:near-${d}`, src: realLayerUrl(aoi, date, `near-${d}`) })),
    ...far.map((d) => ({ d, id: `date:${d}`, src: layerUrl(aoi, d, 's2_rgb') })),
  ].sort((a, b) => a.d.localeCompare(b.d))
  if (!prints.length) return null
  return (
    <div className="sheet-from">
      <h3 id="made-from">What the multi‑date fill is made from</h3>
      <p className="note">The ground under the cloud comes from these dates, fitted to what is still visible on {fmtDate(date)}. Each is drawn with its own contrast.</p>
      <ul aria-labelledby="made-from">
        {prints.map(({ d, id, src }) => (
          <li key={id}>
            <Cell src={src} id={id} label={`The image of ${fmtDate(d)}, which the multi‑date fill was given`} shown={shown} onShow={onShow} />
            <b>{fmtDate(d)}</b> <small>{fmtFar(daysBetween(date, d))}</small>
          </li>
        ))}
      </ul>
    </div>
  )
}

/** A method that failed, or ran with a remark, says so in its own words. Why one could not run at all stands in its row
 *  of the table above. */
function Notices({ result }: { result: CompareResult }) {
  const rows = result.methods.filter((m) => m.status === 'error' || (m.status === 'ok' && m.message))
  if (!rows.length) return null
  return (
    <div className="stack gap-8 sheet-notices">
      {rows.map((m) => (
        <div key={m.method} className="notice" role={m.status === 'ok' ? undefined : 'status'}>
          <span>
            <b>{shortMethod(m.method)}</b>
            {m.status === 'ok' ? ': ' : ' failed: '}
            {m.message}
          </span>
        </div>
      ))}
    </div>
  )
}

function Details({ result, colors }: { result: CompareResult; colors: Record<string, string> }) {
  const { meta } = useData()
  const classes = meta.data?.classes ?? []
  const real = result.mode === 'real' ? result.real : undefined
  const best = rankMethods(result.methods)[0]?.method
  const ran = METHOD_ORDER.flatMap((id) => result.methods.filter((m) => m.method === id && m.status === 'ok'))
  const scored = ran.filter((m) => m.scores.iou_hidden)
  const weights = (
    <p className="note">
      {result.settings.fusion_ckpt && <>Fill model: {checkpointName(meta.data?.checkpoints.fusion, result.settings.fusion_ckpt, 'fusion')}. </>}
      Classifier: {checkpointName(meta.data?.checkpoints.classifier, result.settings.classifier_ckpt, 'classifier')}.
    </p>
  )
  if (unscored(result))
    return (
      <div className="sheet-more">
        <Disclosure summary="What each map puts under the cloud" note="class shares, not checked">
          <CompositionBars
            ariaLabel="Class shares on the hidden pixels, for each method"
            classes={classes}
            rows={ran.map((m) => ({ name: shortMethod(m.method), values: m.scores.fractions_hidden }))}
          />
        </Disclosure>
        <Disclosure summary="About this run" note="the weights, and what is not known">
          <div className="stack gap-8 sheet-notes">
            {weights}
            <p className="note">{result.disclaimer}</p>
          </div>
        </Disclosure>
      </div>
    )
  return (
    <div className="sheet-more">
      {scored.length > 0 && classes.length > 0 && (
        <Disclosure summary="Class by class" note="agreement and class mix under the cloud">
          <div className="sheet-classes">
            <div>
              <h3>Agreement with Dynamic World (IoU)</h3>
              <GroupedBars
                ariaLabel="Agreement per class (IoU) for each method, on the hidden pixels"
                categories={classes.map((c) => c.name)}
                series={scored.map((m) => ({ name: shortMethod(m.method), color: colors[m.method], values: m.scores.iou_hidden ?? [] }))}
              />
              <p className="note">A class that is not under the cloud has no bar.</p>
            </div>
            <div>
              <h3>What each map puts under the cloud</h3>
              <CompositionBars
                ariaLabel="Class shares on the hidden pixels, for the labels and each method"
                classes={classes}
                rows={[
                  ...(result.label_fractions_hidden ? [{ name: 'Dynamic World', values: result.label_fractions_hidden }] : []),
                  ...scored.map((m) => ({ name: shortMethod(m.method), values: m.scores.fractions_hidden })),
                ]}
              />
            </div>
          </div>
        </Disclosure>
      )}
      <Disclosure summary="All scores" note="and the weights behind them">
        <TableWrap label="All scores">
          <table className="table">
            <thead>
              <tr>
                <th>Method</th>
                <th className="num">PSNR, dB</th>
                <th className="num">RMSE</th>
                <th className="num">mIoU, hidden</th>
                <th className="num">Agreement, hidden</th>
                <th className="num">mIoU, whole scene</th>
                <th>Classifier</th>
                <th className="num">Time</th>
              </tr>
            </thead>
            <tbody>
              {METHOD_ORDER.flatMap((id) => result.methods.filter((m) => m.method === id)).map((m) => (
                <tr key={m.method} className={m.method === best ? 'best' : undefined}>
                  <th scope="row">
                    <span className="series">
                      <i className="swatch round" style={{ background: colors[m.method] }} aria-hidden />
                      {shortMethod(m.method)}
                      {m.method === best && <span className="sr-only">(best agreement)</span>}
                    </span>
                  </th>
                  <td className="num">{m.scores.psnr_hidden === null ? (m.method === 'updated' ? 'no image' : 'no fill') : fmtNum(m.scores.psnr_hidden, 2)}</td>
                  <td className="num">{fmtNum(m.scores.rmse_hidden, 4)}</td>
                  <td className="num">{fmtNum(m.scores.miou_hidden, 3)}</td>
                  <td className="num">{fmtPct(m.scores.agree_hidden, 1)}</td>
                  <td className="num">{fmtNum(m.scores.miou_whole, 3)}</td>
                  <td>{m.status === 'ok' ? m.classifier : m.status}</td>
                  <td className="num">{fmtSeconds(m.seconds)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </TableWrap>
        <div className="stack gap-8 sheet-notes">
          <p className="note">
            {fmtPct(result.scene.hidden_fraction)} of the valid pixels are hidden. PSNR and RMSE use a data range of 0.5
            {real ? ' and the clear image' : ' and the true image'}; mIoU and agreement compare land cover with Dynamic World
            {real ? ' on the clear date' : ''}. The bold row agrees best.
            {real && real.visible_floor_psnr !== null && (
              <> For scale: where the cloud left the ground visible, the cloudy date itself scores {fmtNum(real.visible_floor_psnr, 2)} dB against the clear one.</>
            )}
          </p>
          {weights}
          {result.disclaimer && <p className="note">{result.disclaimer}</p>}
        </div>
      </Disclosure>
    </div>
  )
}
