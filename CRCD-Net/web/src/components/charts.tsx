// Hand-drawn SVG charts on the dataviz mark specs: bars at most 24px thick with a 4px rounded data end and a square
// baseline, 2px gaps between touching fills, dots of 11px with a 2px ring of the ground, hairline grid, text in ink
// (never in a series colour), a legend for two series or more, a tooltip on every mark. The numbers are printed beside
// the marks or in a table next to the chart.
import { Fragment, useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import { flushSync } from 'react-dom'
import { fmtCI, fmtNum, fmtPct, fmtPp, fmtSigned, isNum } from '../lib/format'
import { TipRows, useTooltip } from './Tooltip'
import { TableWrap } from './ui'

/** What an A4 sheet leaves between its margins, in px. A chart wider than that is drawn anew for paper, so that its words
 *  stay as large as the text around it. */
export const PAPER = 700

export function useWidth<T extends HTMLElement>(initial = 600): [React.RefObject<T | null>, number] {
  const ref = useRef<T>(null)
  const [w, setW] = useState(initial)
  const [onPaper, setOnPaper] = useState(false)
  useEffect(() => {
    // at once: the browser lays the pages out as soon as these return
    const print = () => flushSync(() => setOnPaper(true))
    const done = () => setOnPaper(false)
    window.addEventListener('beforeprint', print)
    window.addEventListener('afterprint', done)
    return () => {
      window.removeEventListener('beforeprint', print)
      window.removeEventListener('afterprint', done)
    }
  }, [])
  useLayoutEffect(() => {
    if (ref.current) setW(ref.current.getBoundingClientRect().width || initial)
  }, [initial])
  useEffect(() => {
    const el = ref.current
    if (!el || typeof ResizeObserver === 'undefined') return
    const ro = new ResizeObserver(([e]) => setW(Math.max(200, e.contentRect.width)))
    ro.observe(el)
    return () => ro.disconnect()
  }, [])
  return [ref, onPaper ? Math.min(w, PAPER) : w]
}

/** A chart is drawn px for px, for the width it was given. On narrower paper it shrinks as a whole (paper.css). */
const sized = (width: number, height: number) => ({
  width,
  height,
  viewBox: `0 0 ${width} ${height}`,
  preserveAspectRatio: 'xMinYMin meet',
  style: { '--w': `${width}px` } as CSSProperties,
})

let pen: CanvasRenderingContext2D | null | undefined
let space = '0px'
/** Width of a text in the page's own face, measured; an estimate where there is no canvas (tests). */
function textWidth(text: string, px: number, weight = 440): number {
  if (pen === undefined) {
    pen = typeof navigator !== 'undefined' && /jsdom/i.test(navigator.userAgent) ? null : document.createElement('canvas').getContext('2d')
    if (pen) space = getComputedStyle(document.body).wordSpacing || '0px' // the page widens its spaces a little
  }
  if (!pen) return text.length * px * 0.56
  if ('wordSpacing' in pen) pen.wordSpacing = space
  pen.font = `${weight} ${px}px 'Commissioner Variable', 'Segoe UI', sans-serif`
  return pen.measureText(text).width
}

/** Draws again once the web font is in, since the labels are measured with it. */
function useFontReady() {
  const [, set] = useState(false)
  useEffect(() => {
    let live = true
    document.fonts?.ready.then(() => live && set(true))
    return () => {
      live = false
    }
  }, [])
}

const cut = (text: string, room: number, px: number, weight: number): string => {
  if (textWidth(text, px, weight) <= room) return text
  let n = text.length
  while (n > 4 && textWidth(`${text.slice(0, n)}…`, px, weight) > room) n--
  return `${text.slice(0, n).trimEnd()}…`
}

/** A name in one line, or in two when it does not fit: broken before a minus or after a comma where both halves fit,
 *  else at the last space that does. Only a name too long for two lines is cut. */
export function twoLines(text: string, fits: (t: string) => boolean, shorten: (t: string) => string): string[] {
  if (fits(text)) return [text]
  const words = text.split(' ')
  const at = (i: number): [string, string] => [words.slice(0, i).join(' '), words.slice(i).join(' ')]
  let last = 0
  let best = 0
  for (let i = 1; i < words.length; i++) {
    const [a, b] = at(i)
    if (!fits(a)) break
    last = i
    if (fits(b) && (words[i] === '−' || (words[i - 1].endsWith(',') && !words.slice(0, i).includes('−')))) best = i
  }
  const i = best || last
  if (!i) return [shorten(text)]
  const [a, b] = at(i)
  return [a, fits(b) ? b : shorten(b)]
}

const lines = (text: string, room: number, px: number, weight: number) =>
  twoLines(
    text,
    (t) => textWidth(t, px, weight) <= room,
    (t) => cut(t, room, px, weight),
  )

/** Clean ticks for [lo, hi]. */
export function niceTicks(lo: number, hi: number, count = 5): number[] {
  if (!isNum(lo) || !isNum(hi) || hi <= lo) return [lo]
  const span = hi - lo
  const step0 = span / count
  const mag = 10 ** Math.floor(Math.log10(step0))
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => span / s <= count + 0.5) ?? 10 * mag
  const out: number[] = []
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + step * 1e-6; v += step) out.push(Number(v.toFixed(10)))
  return out
}

/** The fewest decimals that write every tick exactly, so a 0.25 step reads 0.25, 0.50, 0.75 and never 0.3, 0.5, 0.8. */
export function tickDigits(ticks: number[], max = 4): number {
  for (let d = 0; d < max; d++) if (ticks.every((t) => Math.abs(t - Number(t.toFixed(d))) < 1e-9)) return d
  return max
}

function vBarPath(x: number, w: number, y0: number, y1: number, r = 4): string {
  const h = y0 - y1
  if (h < 0.5) return ''
  const rr = Math.min(r, w / 2, h / 2)
  return `M${x},${y0} L${x},${y1 + rr} Q${x},${y1} ${x + rr},${y1} L${x + w - rr},${y1} Q${x + w},${y1} ${x + w},${y1 + rr} L${x + w},${y0} Z`
}

// ================================================================ dot + interval
export interface DotRow {
  id: string
  /** '' (and no `sub`): another run of the row above it, drawn close under it */
  label: string
  sub?: string
  value: number | null
  ci?: [number, number] | null
  color: string
  /** a word printed after the numbers, e.g. the saved verdict */
  mark?: string
  tip?: [ReactNode, ReactNode][]
}

const NAME = 16
const SUB = 14
const READ = 15.5
/** the second line of a name */
const MORE = 19

/** Values with their 95% intervals, one row each, on one scale with a named zero line (a gain or a difference) or a
 *  free domain. Every row prints its value and interval at the right, so the numbers can be read across a room. */
export function DotCIChart({
  rows,
  unit = '',
  digits = 2,
  zero = true,
  zeroLabel,
  domain,
  labelWidth = 260,
  valueHead = 'Value',
  markHead,
  ariaLabel,
}: {
  rows: DotRow[]
  unit?: string
  digits?: number
  zero?: boolean
  /** what zero means, printed over its line, e.g. "same as the Gaussian fill" */
  zeroLabel?: string
  domain?: [number, number]
  labelWidth?: number
  /** heading of the printed values, e.g. "Gain, dB" */
  valueHead?: string
  /** heading of the words after them */
  markHead?: string
  ariaLabel: string
}) {
  useFontReady()
  const [ref, width] = useWidth<HTMLDivElement>()
  const tip = useTooltip()
  // Narrow (phone) widths: each row's name sits above its own interval at full width, so a name can never run into a
  // mark. Wide: names in a left column.
  const stacked = width < 620
  const top = zeroLabel ? 52 : 34
  // rows that belong together (the training runs of one model) make one block with one name
  const blocks: { from: number; n: number }[] = []
  rows.forEach((r, i) => (r.label || r.sub || !i ? blocks.push({ from: i, n: 1 }) : blocks[blocks.length - 1].n++))
  const several = blocks.some((b) => b.n > 1)
  const show = (v: number | null) => (zero ? fmtSigned(v, digits) : fmtNum(v, digits))
  const longest = Math.max(...rows.map((r) => Math.max(textWidth(r.label, NAME, 620), textWidth(r.sub ?? '', SUB))), 0) + 4
  const lw = stacked ? 0 : Math.min(labelWidth, width * 0.42, longest)
  const valueW = Math.max(stacked ? 0 : textWidth(valueHead, SUB, 600), ...rows.map((r) => textWidth(show(r.value), READ, 660) + 4))
  const names = rows.map((r) => (r.label ? lines(r.label, stacked ? width - valueW - 14 : lw, NAME, 620) : []))
  const oneH = stacked ? 76 : rows.some((r) => r.sub) ? 54 : rows.length > 14 ? 33 : 42
  const RUN = 24
  const place: { top: number; h: number; cy: number }[] = []
  const rules: number[] = []
  // where the scale's lines are drawn: the whole plot, or, with the names above their marks, only behind the marks
  const lanes: [number, number][] = []
  let y = top
  for (const b of blocks) {
    if (y > top) rules.push(y)
    const more = names[b.from].length > 1 ? MORE : 0
    if (b.n === 1) {
      const h = stacked || rows[b.from].sub ? oneH + more : Math.max(oneH, more ? 50 : 0)
      place.push({ top: y, h, cy: stacked ? y + h - 17 : y + h / 2 })
      lanes.push([y + h - 30, y + h - 4])
      y += h
      continue
    }
    const lead = stacked ? (rows[b.from].sub ? 48 : 29) + more : 10
    lanes.push([y + lead - 1, y + lead + b.n * RUN + 1])
    for (let k = 0; k < b.n; k++) place.push({ top: k ? y + lead + k * RUN : y, h: RUN + (k ? 0 : lead) + (k === b.n - 1 ? 10 : 0), cy: y + lead + k * RUN + RUN / 2 })
    y += lead + b.n * RUN + 10
  }
  const long = y - top > 460 // a long plot repeats its scale at the foot
  const bottom = long ? 34 : 8
  const hasCI = rows.some((r) => r.ci && isNum(r.ci[0]) && isNum(r.ci[1]))
  const ciW = hasCI ? Math.max(...rows.map((r) => textWidth(fmtCI(r.ci, digits), SUB + 0.5))) + 22 : 0
  const markW = rows.some((r) => r.mark) ? Math.max(textWidth(markHead ?? '', SUB, 600), ...rows.map((r) => textWidth(r.mark ?? '', SUB + 0.5))) + 22 : 0
  // the interval column goes first when the plot would get too narrow; it stays in the tooltip
  const showCI = hasCI && (stacked || width - lw - valueW - ciW - markW > 270)
  const readW = stacked ? (several ? valueW + (markW ? markW - 10 : 0) + 14 : 0) : valueW + (showCI ? ciW : 0) + markW + 26
  const x0 = stacked ? 8 : lw + 26
  const x1 = width - 10 - readW
  const ciX = width - (stacked && !several ? 0 : markW ? (stacked ? markW - 10 : markW) : 0)
  const valueX = stacked ? ciX : ciX - (showCI ? ciW : 0)
  const vals = rows.flatMap((r) => [r.value, ...(r.ci ?? [])]).filter(isNum)
  let [lo, hi] = domain ?? [Math.min(...vals, zero ? 0 : Infinity), Math.max(...vals, zero ? 0 : -Infinity)]
  if (!isNum(lo) || !isNum(hi)) [lo, hi] = [0, 1]
  const pad = (hi - lo || Math.abs(hi) || 1) * 0.08
  if (!domain) {
    lo -= pad
    hi += pad
  }
  const axisUnit = unit && (stacked || !valueHead.includes(unit)) ? ` ${unit}` : '' // the head of the values may name it already
  const sx = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0)
  const tickText = (all: number[], i: number) => `${zero ? fmtSigned(all[i], tickDigits(all)) : fmtNum(all[i], tickDigits(all))}${i === all.length - 1 ? axisUnit : ''}`
  const crowded = (all: number[]) => all.some((t, i) => i > 0 && sx(t) - sx(all[i - 1]) < (textWidth(tickText(all, i - 1), SUB) + textWidth(tickText(all, i), SUB)) / 2 + 12)
  let many = Math.max(5, Math.round((x1 - x0) / 80))
  let ticks = niceTicks(lo, hi, many)
  while (many > 2 && crowded(ticks)) ticks = niceTicks(lo, hi, --many)
  const sxc = (v: number) => sx(Math.max(lo, Math.min(hi, v)))
  const off = (v: number) => v < lo || v > hi
  const h = y + bottom
  const hasZero = zero && lo < 0 && hi > 0
  // the zero line's name sits on the side of the line that has room for it
  const zw = zeroLabel ? textWidth(zeroLabel, SUB) : 0
  const zSide = hasZero && sx(0) - x0 > zw + 8 && sx(0) + zw + 8 > x1 ? 'end' : 'start'
  const spans: [number, number][] = stacked ? lanes : [[top, h - bottom]]
  return (
    <div ref={ref} className="chart-box">
      <svg className="chart" {...sized(width, h)} role="img" aria-label={ariaLabel}>
        <g className="grid">
          {spans.map(([a, b]) => ticks.map((t) => <line key={`${a} ${t}`} x1={sx(t)} x2={sx(t)} y1={a} y2={b} />))}
        </g>
        {rules.map((r) => (
          <line key={r} className="rule" x1={0} x2={width} y1={r} y2={r} />
        ))}
        {hasZero && <line className="zero" x1={sx(0)} x2={sx(0)} y1={zeroLabel ? 8 : top - 6} y2={stacked ? top - 4 : h - bottom} />}
        {hasZero && stacked && lanes.map(([a, b]) => <line key={a} className="zero" x1={sx(0)} x2={sx(0)} y1={a} y2={b} />)}
        {hasZero && zeroLabel && (
          <text x={sx(0) + (zSide === 'start' ? 8 : -8)} y={18} textAnchor={zSide}>
            {zeroLabel}
          </text>
        )}
        {[top - 12, ...(long ? [h - 10] : [])].map((ty) => (
          <g className="tick" key={ty}>
            {ticks.map((t, k) =>
              t === 0 && zeroLabel && ty < top ? null : ( // zero is named above its line
                <text key={t} x={Math.min(sx(t), width - textWidth(tickText(ticks, k), SUB) / 2)} y={ty} textAnchor="middle">
                  {tickText(ticks, k)}
                </text>
              ),
            )}
          </g>
        ))}
        {!stacked && (
          <g className="head">
            <text x={valueX} y={top - 12} textAnchor="end">
              {valueHead}
            </text>
            {showCI && (
              <text x={ciX} y={top - 12} textAnchor="end">
                95% interval
              </text>
            )}
            {markW > 0 && (
              <text x={width - markW + 22} y={top - 12}>
                {markHead}
              </text>
            )}
          </g>
        )}
        {rows.map((r, i) => {
          const { top: rowTop, h: rowH, cy } = place[i]
          const block = blocks.find((b) => i >= b.from && i < b.from + b.n)!
          const run = block.n > 1
          const more = names[i].length > 1 ? MORE : 0
          const labelY = stacked ? rowTop + 20 : run ? cy + 5 : cy - (r.sub ? 4 : -5) - more / 2
          const subY = stacked ? rowTop + (r.label ? 39 + more : 20) : run ? cy + 24 + more : r.label ? cy + 15 + more / 2 : cy + 5
          const ok = isNum(r.value)
          const ci = r.ci && isNum(r.ci[0]) && isNum(r.ci[1]) ? r.ci : null
          return (
            <g key={r.id} className="dot-row">
              {names[i].map((line, k) => (
                <text key={line} className="name" x={0} y={labelY + k * MORE}>
                  {line}
                </text>
              ))}
              {r.sub && (
                <text className="sub" x={0} y={subY}>
                  {cut(r.sub, stacked ? width - (showCI ? ciW : 0) : lw, SUB, 440)}
                </text>
              )}
              {ok && (
                <text className="read" x={valueX} y={stacked && !run ? rowTop + 20 : cy + 5.5} textAnchor="end">
                  {show(r.value)}
                </text>
              )}
              {ok && showCI && ci && !(stacked && run) && (
                <text className="ci-read" x={ciX} y={stacked ? rowTop + 39 + more : cy + 5} textAnchor="end">
                  {fmtCI(ci, digits)}
                </text>
              )}
              {r.mark && (!stacked || several) && (
                <text className="ci-read" x={width - markW + (stacked ? 20 : 22)} y={cy + 5}>
                  {r.mark}
                </text>
              )}
              {ok && !off(r.value!) && ci && (
                <g fill={r.color}>
                  <rect className="mv" x={sxc(ci[0])} y={cy - 1} width={Math.max(0, sxc(ci[1]) - sxc(ci[0]))} height={2} />
                  {!off(ci[0]) && <rect className="mv" x={sx(ci[0]) - 1} y={cy - 6} width={2} height={12} />}
                  {!off(ci[1]) && <rect className="mv" x={sx(ci[1]) - 1} y={cy - 6} width={2} height={12} />}
                </g>
              )}
              {ok && !off(r.value!) && (
                <circle className="mv" cx={sx(r.value!)} cy={cy} r={6.5} fill={r.color} stroke="var(--chart-surface)" strokeWidth={2} />
              )}
              {ok && off(r.value!) && (
                <g>
                  {/* off the scale: an edge marker says so; the value itself is in the readout column */}
                  <path d={r.value! < lo ? `M${x0},${cy} l9,-6 l0,12 z` : `M${x1},${cy} l-9,-6 l0,12 z`} fill={r.color} />
                  <text className="over" x={r.value! < lo ? x0 + 15 : x1 - 15} y={cy + 5} textAnchor={r.value! < lo ? 'start' : 'end'}>
                    off scale
                  </text>
                </g>
              )}
              {!ok && (
                <text x={x0} y={cy + 5}>
                  no value
                </text>
              )}
              <rect
                className="hit"
                x={0}
                y={rowTop}
                width={width}
                height={rowH}
                {...tip.bind(
                  <TipRows
                    title={r.label || r.sub || rows[block.from].label}
                    rows={[
                      ['Value', `${show(r.value)}${unit ? ` ${unit}` : ''}`],
                      ...(ci ? ([['95% interval', `${show(ci[0])} to ${show(ci[1])}`]] as [ReactNode, ReactNode][]) : []),
                      ...(r.mark ? ([[markHead ?? 'Verdict', r.mark]] as [ReactNode, ReactNode][]) : []),
                      ...(r.tip ?? []),
                    ]}
                  />,
                )}
              />
            </g>
          )
        })}
      </svg>
    </div>
  )
}

// ================================================================ foretold against measured (one dot per scene)
export interface PairDot {
  id: string
  /** foretold and measured */
  x: number
  y: number
  /** drawn as a ring instead of a disc */
  ring?: boolean
  name: string
}

/** The dot nearest to the pointer over a plot whose frame starts at `corner`, if one lies within 26 px. */
function nearest<T>(e: React.PointerEvent<SVGRectElement>, corner: [number, number], dots: T[], at: (d: T) => [number, number]): T | null {
  const box = e.currentTarget.getBoundingClientRect()
  const [px, py] = [e.clientX - box.left + corner[0], e.clientY - box.top + corner[1]]
  let best: T | null = null
  let d = 26
  for (const p of dots) {
    const [x, y] = at(p)
    const r = Math.hypot(x - px, y - py)
    if (r < d) [best, d] = [p, r]
  }
  return best
}

/** What was foretold against what came out, on the same scale both ways: on the diagonal the two are equal, in the shaded
 *  band they lie within `margin` of each other. The nearest dot answers the pointer; the numbers are in a table for
 *  screen readers. */
export function PairPlot({
  dots,
  domain: [lo, hi],
  margin,
  color,
  names: [xName, yName],
  unit,
  legend,
  ariaLabel,
  children,
}: {
  dots: PairDot[]
  domain: [number, number]
  margin: number
  color: string
  names: [string, string]
  unit: string
  /** what a disc, a ring and the band stand for */
  legend: { disc: string; ring: string; band: string }
  ariaLabel: string
  /** what the plot says, under its legend */
  children?: ReactNode
}) {
  const [ref, width] = useWidth<HTMLDivElement>(420)
  const tip = useTooltip()
  const [near, setNear] = useState<string | null>(null)
  const [left, top, bottom] = [34, 30, 50]
  const side = Math.min(width, 430) - left - 8
  const sx = (v: number) => left + ((v - lo) / (hi - lo)) * side
  const sy = (v: number) => top + side - ((v - lo) / (hi - lo)) * side
  const ticks = niceTicks(lo, hi, 5)
  // the band, cut off at the frame of the plot
  const band = [
    [lo, lo],
    [lo + margin, lo],
    [hi, hi - margin],
    [hi, hi],
    [hi - margin, hi],
    [lo, lo + margin],
  ]
  const find = (e: React.PointerEvent<SVGRectElement>) => {
    const best = nearest(e, [left, top], dots, (p) => [sx(p.x), sy(p.y)])
    setNear(best?.id ?? null)
    if (!best) return tip.hide()
    tip.show(
      e,
      <TipRows
        title={best.name}
        rows={[
          [xName, `${fmtNum(best.x, 1)} ${unit}`],
          [yName, `${fmtNum(best.y, 1)} ${unit}`],
          ['Difference', `${fmtSigned(best.y - best.x, 1)} ${unit}`],
        ]}
      />,
    )
  }
  const mark = (p: PairDot, on: boolean) => (
    <circle
      key={p.id}
      className="mv"
      cx={sx(p.x)}
      cy={sy(p.y)}
      r={(p.ring ? 4.75 : 6.5) + (on ? 1.5 : 0)}
      fill={p.ring ? 'var(--chart-surface)' : color}
      stroke={p.ring ? color : 'var(--chart-surface)'}
      strokeWidth={p.ring ? 2 : 1.5}
    />
  )
  const rings = dots.filter((p) => p.ring)
  const discs = dots.filter((p) => !p.ring)
  return (
    <div ref={ref} className="pair-plot">
      <svg className="chart" {...sized(left + side + 8, top + side + bottom)} role="img" aria-label={ariaLabel}>
        <polygon className="pair-band" points={band.map(([x, y]) => `${sx(x)},${sy(y)}`).join(' ')} />
        <g className="grid">
          {ticks.map((t) => (
            <Fragment key={t}>
              <line x1={sx(t)} x2={sx(t)} y1={top} y2={top + side} />
              <line x1={left} x2={left + side} y1={sy(t)} y2={sy(t)} />
            </Fragment>
          ))}
        </g>
        <line className="zero" x1={sx(lo)} y1={sy(lo)} x2={sx(hi)} y2={sy(hi)} />
        <g className="tick">
          {ticks.map((t) => (
            <Fragment key={t}>
              <text x={sx(t)} y={top + side + 20} textAnchor="middle">
                {fmtNum(t, 0)}
              </text>
              <text x={left - 9} y={sy(t) + 5} textAnchor="end">
                {fmtNum(t, 0)}
              </text>
            </Fragment>
          ))}
        </g>
        <g className="head">
          <text x={0} y={14}>
            {yName}, {unit}
          </text>
          <text x={left + side} y={top + side + 43} textAnchor="end">
            {xName}, {unit}
          </text>
        </g>
        {rings.map((p) => mark(p, p.id === near))}
        {discs.map((p) => mark(p, p.id === near))}
        <rect
          className="hit"
          x={left}
          y={top}
          width={side}
          height={side}
          onPointerMove={find}
          onPointerLeave={() => {
            setNear(null)
            tip.hide()
          }}
        />
      </svg>
      <div>
        <ul className="legend">
          {discs.length > 0 && (
            <li>
              <svg width="14" height="14" aria-hidden>
                <circle cx="7" cy="7" r="6" fill={color} />
              </svg>
              {legend.disc}
            </li>
          )}
          {rings.length > 0 && (
            <li>
              <svg width="14" height="14" aria-hidden>
                <circle cx="7" cy="7" r="5" fill="var(--chart-surface)" stroke={color} strokeWidth="2" />
              </svg>
              {legend.ring}
            </li>
          )}
          <li>
            <svg width="14" height="14" aria-hidden>
              <rect className="pair-band" width="14" height="14" />
              <line x1="0" y1="14" x2="14" y2="0" stroke="var(--ink)" strokeWidth="1.5" />
            </svg>
            {legend.band}
          </li>
        </ul>
        {children}
      </div>
      <div className="sr-only">
        <table>
          <caption>{ariaLabel}</caption>
          <thead>
            <tr>
              <th scope="col">Scene</th>
              <th scope="col">
                {xName}, {unit}
              </th>
              <th scope="col">
                {yName}, {unit}
              </th>
            </tr>
          </thead>
          <tbody>
            {dots.map((p) => (
              <tr key={p.id}>
                <th scope="row">{p.name}</th>
                <td>{fmtNum(p.x, 1)}</td>
                <td>{fmtNum(p.y, 1)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

// ================================================================ what is gained against what it costs
export interface TradeDot {
  id: string
  /** both a share, 0 to 1 */
  x: number
  y: number
  name: string
  /** the word beside it, and on which side it finds room */
  label: string
  side: 'left' | 'right'
  color: string
  shape: 'disc' | 'diamond'
  tip?: [string, ReactNode][]
}

const diamond = (x: number, y: number, r: number) => `${x},${y - r} ${x + r},${y} ${x},${y + r} ${x - r},${y}`

/** Two shares that pull against each other, one dot per setting; the settings of one method are joined. */
/** How far the word beside a dot moves down or up so that no line runs through it. `lines`: their points on the page. */
export function wordShift(word: { x: number; y: number; wide: number; side: 'left' | 'right' }, lines: [number, number][][]): number {
  const x = word.side === 'left' ? word.x - word.wide : word.x
  const crossed = (y: number) =>
    lines.some((l) =>
      l.slice(1).some(([bx, by], i) => {
        const [ax, ay] = l[i]
        return Array.from({ length: 41 }, (_, k) => k / 40).some((t) => {
          const [px, py] = [ax + t * (bx - ax), ay + t * (by - ay)]
          return px > x && px < x + word.wide && Math.abs(py - y) < 8
        })
      }),
    )
  return [0, 13, -13].find((dy) => !crossed(word.y + dy)) ?? 0
}

export function TradePlot({
  methods,
  names: [xName, yName],
  max,
  floor,
  legend,
  ariaLabel,
  children,
}: {
  methods: TradeDot[][]
  names: [string, string]
  max: [number, number]
  /** what a guess would reach on the upright scale */
  floor: { y: number; label: string }
  legend: { shape: 'disc' | 'diamond'; color: string; text: string }[]
  ariaLabel: string
  children?: ReactNode
}) {
  const [ref, width] = useWidth<HTMLDivElement>(480)
  const tip = useTooltip()
  const [near, setNear] = useState<string | null>(null)
  const [left, top, bottom] = [46, 30, 50]
  const w = Math.min(width, 480) - left - 10
  const h = Math.round(w * 0.78)
  const sx = (v: number) => left + (v / max[0]) * w
  const sy = (v: number) => top + h - (v / max[1]) * h
  const dots = methods.flat()
  const lines = methods.map((m) => m.map((p): [number, number] => [sx(p.x), sy(p.y)]))
  const pct = (v: number) => fmtPct(v, 0)
  const find = (e: React.PointerEvent<SVGRectElement>) => {
    const best = nearest(e, [left, top], dots, (p) => [sx(p.x), sy(p.y)])
    setNear(best?.id ?? null)
    if (!best) return tip.hide()
    tip.show(e, <TipRows title={best.name} rows={[[yName, pct(best.y)], [xName, pct(best.x)], ...(best.tip ?? [])]} />)
  }
  const mark = (p: Pick<TradeDot, 'shape' | 'color'>, x: number, y: number, r: number) =>
    p.shape === 'disc' ? (
      <circle className="trade-mark" cx={x} cy={y} r={r} fill={p.color} />
    ) : (
      <polygon className="trade-mark" points={diamond(x, y, r + 1.5)} fill={p.color} />
    )
  return (
    <div ref={ref} className="pair-plot">
      <svg className="chart" {...sized(left + w + 10, top + h + bottom)} role="img" aria-label={ariaLabel}>
        <g className="grid">
          {niceTicks(0, max[0], 4).map((t) => (
            <line key={t} x1={sx(t)} x2={sx(t)} y1={top} y2={top + h} />
          ))}
          {niceTicks(0, max[1], 5).map((t) => (
            <line key={t} x1={left} x2={left + w} y1={sy(t)} y2={sy(t)} />
          ))}
        </g>
        <g className="tick">
          {niceTicks(0, max[0], 4).map((t) => (
            <text key={t} x={sx(t)} y={top + h + 20} textAnchor="middle">
              {pct(t)}
            </text>
          ))}
          {niceTicks(0, max[1], 5).map((t) => (
            <text key={t} x={left - 9} y={sy(t) + 5} textAnchor="end">
              {pct(t)}
            </text>
          ))}
        </g>
        <g className="head">
          <text x={0} y={14}>
            {yName}
          </text>
          <text x={left + w} y={top + h + 43} textAnchor="end">
            {xName}
          </text>
        </g>
        <line className="trade-floor" x1={left} x2={left + w} y1={sy(floor.y)} y2={sy(floor.y)} />
        <text className="over" x={left + 6} y={sy(floor.y) - 7}>
          {floor.label}
        </text>
        {methods.map((m, i) => (
          <polyline key={m[0]?.id} className="trade-line" points={lines[i].map((p) => p.join(',')).join(' ')} />
        ))}
        {dots.map((p) => {
          const x = sx(p.x) + (p.side === 'left' ? -13 : 13)
          return (
            <text
              key={p.id}
              className="over"
              x={x}
              y={sy(p.y) + 5 + wordShift({ x, y: sy(p.y), wide: 8 * p.label.length, side: p.side }, lines)}
              textAnchor={p.side === 'left' ? 'end' : 'start'}
            >
              {p.label}
            </text>
          )
        })}
        {dots.map((p) => (
          <Fragment key={p.id}>{mark(p, sx(p.x), sy(p.y), p.id === near ? 8 : 6.5)}</Fragment>
        ))}
        <rect
          className="hit"
          x={left}
          y={top}
          width={w}
          height={h}
          onPointerMove={find}
          onPointerLeave={() => {
            setNear(null)
            tip.hide()
          }}
        />
      </svg>
      <div>
        <ul className="legend">
          {legend.map((l) => (
            <li key={l.text}>
              <svg width="16" height="16" aria-hidden>
                {mark(l, 8, 8, 6)}
              </svg>
              {l.text}
            </li>
          ))}
        </ul>
        {children}
      </div>
      <div className="sr-only">
        <table>
          <caption>{ariaLabel}</caption>
          <thead>
            <tr>
              <th scope="col">Way</th>
              <th scope="col">{yName}</th>
              <th scope="col">{xName}</th>
            </tr>
          </thead>
          <tbody>
            {dots.map((p) => (
              <tr key={p.id}>
                <th scope="row">{p.name}</th>
                <td>{pct(p.y)}</td>
                <td>{pct(p.x)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

// ================================================================ grouped bars (classes x series)
export interface Series {
  name: string
  color: string
  values: (number | null)[]
}

export function GroupedBars({
  categories,
  series,
  max = 1,
  format = (v: number) => fmtNum(v, 2),
  ariaLabel,
  height = 270,
}: {
  categories: string[]
  series: Series[]
  max?: number
  format?: (v: number) => string
  ariaLabel: string
  height?: number
}) {
  const [ref, width] = useWidth<HTMLDivElement>()
  const tip = useTooltip()
  const left = 42
  const top = 12
  const bottom = 34
  const plotW = width - left - 4
  const band = plotW / Math.max(categories.length, 1)
  const gap = 2
  const barW = Math.max(4, Math.min(24, (band * 0.72 - gap * (series.length - 1)) / Math.max(series.length, 1)))
  const groupW = series.length * barW + (series.length - 1) * gap
  const y0 = height - bottom
  const sy = (v: number) => y0 - (Math.max(0, Math.min(v, max)) / max) * (y0 - top)
  const ticks = niceTicks(0, max, 4)
  return (
    <div ref={ref} className="chart-box">
      {series.length > 1 && (
        <ul className="legend">
          {series.map((s) => (
            <li key={s.name}>
              <i className="swatch" style={{ background: s.color }} />
              {s.name}
            </li>
          ))}
        </ul>
      )}
      <svg className="chart" {...sized(width, height)} role="img" aria-label={ariaLabel}>
        <g className="grid">
          {ticks.map((t) => (
            <line key={t} x1={left} x2={width - 4} y1={sy(t)} y2={sy(t)} />
          ))}
        </g>
        <g className="tick">
          {ticks.map((t) => (
            <text key={t} x={left - 8} y={sy(t) + 5} textAnchor="end">
              {format(t)}
            </text>
          ))}
        </g>
        {categories.map((c, ci) => {
          const gx = left + ci * band + (band - groupW) / 2
          return (
            <g key={c}>
              {series.map((s, si) => {
                const v = s.values[ci]
                const x = gx + si * (barW + gap)
                return (
                  <g key={s.name}>
                    {isNum(v) && <path d={vBarPath(x, barW, y0, sy(v))} fill={s.color} />}
                    <rect
                      className="hit"
                      x={x - gap / 2}
                      y={top}
                      width={barW + gap}
                      height={y0 - top}
                      {...tip.bind(<TipRows title={`${c}, ${s.name}`} rows={[['Value', isNum(v) ? format(v) : 'not present']]} />)}
                    />
                  </g>
                )
              })}
              <text x={left + ci * band + band / 2} y={height - 11} textAnchor="middle">
                {band < 84 ? (SHORT_CLASS[c] ?? c) : c}
              </text>
            </g>
          )
        })}
        <line className="zero" x1={left} x2={width - 4} y1={y0} y2={y0} />
      </svg>
    </div>
  )
}

// ================================================================ segmented composition bars (one whole per row)
function textOn(hex: string): string {
  const n = parseInt(hex.slice(1), 16)
  const [r, g, b] = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((c) => {
    const s = c / 255
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4
  })
  const L = 0.2126 * r + 0.7152 * g + 0.0722 * b
  // dark text from L 0.18 up: white on mid-tones (forest green, the mid blues) fell under 4.5:1
  return L > 0.18 ? '#171815' : '#ffffff'
}

export function CompositionBars({
  rows,
  classes,
  ariaLabel,
}: {
  rows: { name: string; values: Record<string, number> | (number | null)[] | null }[]
  classes: { name: string; color: string }[]
  ariaLabel: string
}) {
  useFontReady()
  const [ref, width] = useWidth<HTMLDivElement>()
  const tip = useTooltip()
  const lw = Math.min(width * 0.36, Math.max(...rows.map((r) => textWidth(r.name, NAME, 440)), 1))
  const barH = 24
  const rowH = 44
  const x0 = lw + 16
  const plotW = width - x0
  const get = (r: (typeof rows)[number], i: number): number => {
    if (!r.values) return 0
    const v = Array.isArray(r.values) ? r.values[i] : r.values[classes[i].name]
    return isNum(v) ? v : 0
  }
  return (
    <div ref={ref} className="chart-box">
      <ul className="legend">
        {classes.map((c) => (
          <li key={c.name}>
            <i className="swatch" style={{ background: c.color }} />
            {c.name}
          </li>
        ))}
      </ul>
      <svg className="chart" {...sized(width, rows.length * rowH)} role="img" aria-label={ariaLabel}>
        {rows.map((r, ri) => {
          const y = ri * rowH + (rowH - barH) / 2
          const total = classes.reduce((s, _, i) => s + get(r, i), 0) || 1
          let x = x0
          return (
            <g key={r.name}>
              <text className="name plain" x={0} y={y + barH / 2 + 5}>
                {cut(r.name, lw + 2, NAME, 440)}
              </text>
              {classes.map((c, i) => {
                const share = get(r, i) / total
                const w = share * plotW
                const sx = x
                x += w
                if (w < 0.5) return null
                const inner = Math.max(0, w - 2)
                const label = fmtPct(share)
                return (
                  <g key={c.name}>
                    <rect x={sx} y={y} width={inner} height={barH} fill={c.color} />
                    {inner > textWidth(label, SUB, 600) + 14 && (
                      <text className="in-bar" x={sx + 7} y={y + barH / 2 + 5} style={{ fill: textOn(c.color) }}>
                        {label}
                      </text>
                    )}
                    <rect className="hit" x={sx} y={y} width={w} height={barH} {...tip.bind(<TipRows title={r.name} rows={[[c.name, fmtPct(share, 1)]]} />)} />
                  </g>
                )
              })}
            </g>
          )
        })}
      </svg>
    </div>
  )
}

// ================================================================ before and after (one share per class, two dates)
export function BeforeAfter({
  rows,
  from,
  to,
  ariaLabel,
}: {
  rows: { name: string; color: string; before: number | null; after: number | null }[]
  /** names of the two dates */
  from: string
  to: string
  ariaLabel: string
}) {
  useFontReady()
  const [ref, width] = useWidth<HTMLDivElement>()
  const tip = useTooltip()
  const rowH = 44
  const top = 30
  const lw = Math.max(...rows.map((r) => textWidth(r.name, NAME, 440)), 1) + 26
  const readW = Math.max(...rows.map((r) => textWidth(fmtPp(isNum(r.after) && isNum(r.before) ? r.after - r.before : null), READ, 660))) + 6
  const x0 = lw + 14
  const x1 = width - readW - 20
  const max = Math.max(0.05, ...rows.flatMap((r) => [r.before ?? 0, r.after ?? 0])) * 1.04
  const sx = (v: number) => x0 + (v / max) * (x1 - x0)
  const ticks = niceTicks(0, max, Math.max(2, Math.floor((x1 - x0) / 80)))
  const h = top + rows.length * rowH
  return (
    <div ref={ref} className="chart-box">
      <ul className="legend">
        <li>
          <svg width="14" height="14" aria-hidden>
            <circle cx="7" cy="7" r="5" fill="var(--chart-surface)" stroke="var(--ink)" strokeWidth="2" />
          </svg>
          {from}
        </li>
        <li>
          <svg width="14" height="14" aria-hidden>
            <circle cx="7" cy="7" r="6" fill="var(--ink)" />
          </svg>
          {to}
        </li>
      </ul>
      <svg className="chart" {...sized(width, h)} role="img" aria-label={ariaLabel}>
        <g className="grid">
          {ticks.map((t) => (
            <line key={t} x1={sx(t)} x2={sx(t)} y1={top - 4} y2={h} />
          ))}
        </g>
        <g className="tick">
          {ticks.map((t) => (
            <text key={t} x={sx(t)} y={top - 12} textAnchor="middle">
              {fmtPct(t)}
            </text>
          ))}
          <text x={width} y={top - 12} textAnchor="end">
            change
          </text>
        </g>
        {rows.map((r, i) => {
          const y = top + i * rowH + rowH / 2
          const both = isNum(r.before) && isNum(r.after)
          const d = both ? r.after! - r.before! : null
          return (
            <g key={r.name}>
              <rect x={0} y={y - 7} width={14} height={14} fill={r.color} stroke="var(--ink)" strokeOpacity={0.35} />
              <text className="name plain" x={24} y={y + 5.5}>
                {r.name}
              </text>
              {both && (
                <rect className="mv" x={sx(Math.min(r.before!, r.after!))} y={y - 1.5} width={Math.abs(sx(r.after!) - sx(r.before!))} height={3} fill="var(--ink)" />
              )}
              {isNum(r.before) && <circle className="mv" cx={sx(r.before)} cy={y} r={5.5} fill="var(--chart-surface)" stroke="var(--ink)" strokeWidth={2} />}
              {isNum(r.after) && <circle className="mv" cx={sx(r.after)} cy={y} r={6.5} fill="var(--ink)" stroke="var(--chart-surface)" strokeWidth={1.5} />}
              <text className="read" x={width} y={y + 5.5} textAnchor="end">
                {fmtPp(d)}
              </text>
              <rect
                className="hit"
                x={0}
                y={y - rowH / 2}
                width={width}
                height={rowH}
                {...tip.bind(
                  <TipRows
                    title={r.name}
                    rows={[
                      [from, fmtPct(r.before, 1)],
                      [to, fmtPct(r.after, 1)],
                      ['Change', fmtPp(d, 2)],
                    ]}
                  />,
                )}
              />
            </g>
          )
        })}
      </svg>
    </div>
  )
}

// ================================================================ transition matrix (row-normalised heat table)
/** Short column heads so five classes fit a phone; the full name stays on the abbr. */
const SHORT_CLASS: Record<string, string> = { Agriculture: 'Agri.', 'Bare Land': 'Bare' }

/** Where each class went. Pixels that kept their class sit on the outlined diagonal; the moves are shaded in ink, the
 *  largest move darkest. */
export function TransitionMatrix({
  classes,
  matrix,
  colors,
  from,
  to,
}: {
  classes: string[]
  matrix: number[][] // fractions of all pixels; rows = date 1
  colors: string[]
  from: string
  to: string
}) {
  const tip = useTooltip()
  const rowSum = matrix.map((r) => r.reduce((a, b) => a + b, 0))
  const share = (i: number, j: number) => (rowSum[i] > 0 ? matrix[i][j] / rowSum[i] : 0)
  // shaded against at least 20%, so that a few percent never look like a landslide
  const most = Math.max(0.2, ...matrix.flatMap((r, i) => (rowSum[i] > 0.002 ? r.map((_, j) => (i === j ? 0 : share(i, j))) : [])))
  // percent of ink in a cell. The middle greys are left out: on them neither black nor white figures read well.
  const ink = (s: number) => {
    const k = Math.round(Math.min(1, s / most) * 78)
    return k > 38 ? Math.round(62 + (k - 38) * 0.4) : k
  }
  return (
    <TableWrap label={`Where each class of ${from} went by ${to}, in percent of that class`}>
      <table className="matrix" aria-label={`Where each class of ${from} went by ${to}, in percent of that class`}>
        <thead>
          <tr>
            <th scope="col">
              <span className="sr-only">Class on </span>
              {from}
            </th>
            {classes.map((c, j) => (
              <th key={c} scope="col">
                <i className="swatch" style={{ background: colors[j] }} aria-hidden />
                <abbr title={c}>{SHORT_CLASS[c] ?? c}</abbr>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((r, i) => (
            <tr key={classes[i]}>
              <th scope="row">
                <i className="swatch" style={{ background: colors[i] }} aria-hidden />
                <span>
                  {classes[i]}
                  <small>{fmtPct(rowSum[i], 1)} of pixels</small>
                </span>
              </th>
              {r.map((v, j) => {
                const s = share(i, j)
                const k = i === j ? 0 : ink(s)
                return (
                  <td
                    key={j}
                    className={i === j ? 'stayed' : undefined}
                    style={k > 2 ? { background: `color-mix(in srgb, var(--ink) ${k}%, var(--card))`, color: k > 38 ? 'var(--card)' : undefined } : undefined}
                    {...tip.bind(
                      <TipRows
                        title={i === j ? `${classes[i]}, unchanged` : `${classes[i]} to ${classes[j]}`}
                        rows={[
                          [`Share of ${classes[i]} on ${from}`, fmtPct(s, 1)],
                          ['Share of all pixels', fmtPct(v, 2)],
                        ]}
                      />,
                    )}
                  >
                    {rowSum[i] > 0 ? (s > 0 && s < 0.005 ? '<1%' : fmtPct(s)) : '—'}
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </TableWrap>
  )
}

/** Rows of name and value, for a tooltip-free list next to a chart. */
export function Facts({ rows }: { rows: [ReactNode, ReactNode][] }) {
  return (
    <dl className="facts">
      {rows.map(([k, v], i) => (
        <Fragment key={i}>
          <dt>{k}</dt>
          <dd>{v}</dd>
        </Fragment>
      ))}
    </dl>
  )
}
