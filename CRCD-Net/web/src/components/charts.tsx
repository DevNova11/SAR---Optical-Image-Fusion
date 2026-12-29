// Hand-rolled SVG charts following the dataviz mark specs: bars <= 24px with a 4px rounded data end and a square
// baseline, 2px surface gaps between touching marks, dots >= 8px with a 2px surface ring, 1px recessive grid,
// text in text tokens (never the series colour), a legend for >= 2 series, and a hover tooltip on every mark.
// Every chart sits next to a table with the same numbers.
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { fmtCI, fmtNum, fmtPct, fmtPp, fmtSigned, isNum } from '../lib/format'
import { useTheme } from '../lib/theme'
import { TipRows, useTooltip } from './Tooltip'

export function useWidth<T extends HTMLElement>(initial = 600): [React.RefObject<T | null>, number] {
  const ref = useRef<T>(null)
  const [w, setW] = useState(initial)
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
  return [ref, w]
}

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

/** Path for a bar with 4px rounded data end and square baseline. Horizontal bars grow from x0 to x1. */
function hBarPath(x0: number, x1: number, y: number, h: number, r = 4): string {
  const w = x1 - x0
  if (Math.abs(w) < 0.5) return ''
  const dir = Math.sign(w)
  const rr = Math.min(r, Math.abs(w) / 2, h / 2)
  const xe = x1 - dir * rr
  return `M${x0},${y} L${xe},${y} Q${x1},${y} ${x1},${y + rr} L${x1},${y + h - rr} Q${x1},${y + h} ${xe},${y + h} L${x0},${y + h} Z`
}

function vBarPath(x: number, w: number, y0: number, y1: number, r = 4): string {
  const h = y0 - y1
  if (h < 0.5) return ''
  const rr = Math.min(r, w / 2, h / 2)
  return `M${x},${y0} L${x},${y1 + rr} Q${x},${y1} ${x + rr},${y1} L${x + w - rr},${y1} Q${x + w},${y1} ${x + w},${y1 + rr} L${x + w},${y0} Z`
}

// ================================================================ dot + CI
export interface DotRow {
  id: string
  label: string
  sub?: string
  value: number | null
  ci?: [number, number] | null
  color: string
  tip?: [ReactNode, ReactNode][]
}

/** A surface-coloured outline behind text, so grid lines crossing a stacked label do not cut through it. */
const HALO = { stroke: 'var(--chart-surface)', strokeWidth: 5, paintOrder: 'stroke', strokeLinejoin: 'round' } as const

/** Width of a mono readout at 12.5px (IBM Plex Mono is 0.6em a character). */
const monoW = (chars: number) => chars * 7.6

/** Horizontal dot plot with 95% CI whiskers and a zero line (for gains / differences) or a free domain. Every row
 *  prints its value and interval at the right, so the numbers can be read from across the room without a hover. */
export function DotCIChart({
  rows,
  unit = '',
  digits = 2,
  zero = true,
  domain,
  labelWidth = 220,
  valueHead = 'Value',
  ariaLabel,
}: {
  rows: DotRow[]
  unit?: string
  digits?: number
  zero?: boolean
  domain?: [number, number]
  labelWidth?: number
  /** heading of the printed values, e.g. "Gain, dB" */
  valueHead?: string
  ariaLabel: string
}) {
  const [ref, width] = useWidth<HTMLDivElement>()
  const tip = useTooltip()
  // Narrow (phone) widths: each run's name and sublabel sit above its own CI line at full width, so a name can never
  // run into a bar, the zero line or an off-scale marker. Wide: names in a left column, as before.
  const stacked = width < 600
  const rowH = stacked ? 74 : 48
  const top = 34
  const bottom = 34
  // the name column is as wide as its longest name or sub-line, up to labelWidth; the plot gets the rest
  const longest = Math.max(...rows.map((r) => Math.max(r.label.length * 7.75, (r.sub?.length ?? 0) * 7)), 0) + 8
  const lw = stacked ? 0 : Math.min(labelWidth, width * 0.42, longest)
  // the printed readout: signed where the plot is about a difference from zero
  const show = (v: number | null) => (zero ? fmtSigned(v, digits) : fmtNum(v, digits))
  const hasCI = rows.some((r) => r.ci && isNum(r.ci[0]) && isNum(r.ci[1]))
  const valueW = monoW(Math.max(stacked ? 0 : valueHead.length, ...rows.map((r) => show(r.value).length)))
  const ciW = hasCI ? monoW(Math.max(...rows.map((r) => fmtCI(r.ci, digits).length))) + 14 : 0
  // the interval column goes first when the plot would get too narrow; it stays in the tooltip
  const showCI = hasCI && (stacked || width - lw - valueW - ciW > 260)
  const readW = stacked ? 0 : valueW + (showCI ? ciW : 0) + 24
  // names are cut to the room they have, not to a fixed count (15px bold Atkinson measures 7.35px a character on
  // average, 7.75 at most, on the Results run names)
  const maxChars = Math.max(24, Math.floor((stacked ? width - valueW - 16 : lw) / 7.5))
  const x0 = stacked ? 10 : lw + 12
  const x1 = width - 16 - readW
  const valueX = stacked ? width : width - (showCI ? ciW : 0)
  const vals = rows.flatMap((r) => [r.value, ...(r.ci ?? [])]).filter(isNum)
  let [lo, hi] = domain ?? [Math.min(...vals, zero ? 0 : Infinity), Math.max(...vals, zero ? 0 : -Infinity)]
  if (!isNum(lo) || !isNum(hi)) [lo, hi] = [0, 1]
  const pad = (hi - lo || Math.abs(hi) || 1) * 0.08
  if (!domain) {
    lo -= pad
    hi += pad
  }
  const ticks = niceTicks(lo, hi, Math.max(3, Math.floor((x1 - x0) / 90)))
  const tickD = tickDigits(ticks)
  const sx = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0)
  const sxc = (v: number) => sx(Math.max(lo, Math.min(hi, v)))
  const off = (v: number) => v < lo || v > hi
  const h = top + rows.length * rowH + bottom
  return (
    <div ref={ref} style={{ width: '100%' }}>
      <svg className="chart" width={width} height={h} role="img" aria-label={ariaLabel}>
        <g className="grid">
          {ticks.map((t) => (
            <line key={t} x1={sx(t)} x2={sx(t)} y1={top} y2={h - bottom} />
          ))}
        </g>
        {zero && lo < 0 && hi > 0 && <line className="zero" x1={sx(0)} x2={sx(0)} y1={top - 4} y2={h - bottom} />}
        {/* the axis is labelled at the top too, so a long plot shows its scale in the first screen */}
        {[top - 14, h - 10].map((ty) => (
          <g className="tick" key={ty}>
            {ticks.map((t) => (
              <text key={t} x={sx(t)} y={ty} textAnchor="middle">
                {fmtNum(t, tickD)}
                {unit && t === 0 ? ` ${unit}` : ''}
              </text>
            ))}
          </g>
        ))}
        {!stacked && (
          <g>
            <text x={valueX} y={top - 14} textAnchor="end">
              {valueHead}
            </text>
            {showCI && (
              <text x={width} y={top - 14} textAnchor="end">
                95% CI
              </text>
            )}
          </g>
        )}
        {rows.map((r, i) => {
          const rowTop = top + i * rowH
          const cy = stacked ? rowTop + rowH - 14 : rowTop + rowH / 2
          const labelY = stacked ? rowTop + 17 : cy - (r.sub ? 5 : -5)
          // a row with no label (a later seed of the group above) centres its sub-line on the dot
          const subY = stacked ? rowTop + (r.label ? 35 : 17) : r.label ? cy + 14 : cy + 5
          const ok = isNum(r.value)
          return (
            <g key={r.id}>
              <text x={0} y={labelY} style={{ fill: 'var(--ink)', fontSize: 15, fontWeight: 700, ...(stacked ? HALO : {}) }}>
                {r.label.length > maxChars ? `${r.label.slice(0, maxChars - 1)}…` : r.label}
              </text>
              {r.sub && (
                <text x={0} y={subY} style={{ fontSize: 13.5, ...(stacked ? HALO : {}) }}>
                  {/* stacked (phone): only the first part (the run ID) fits the width; the rest is in the colour and legend */}
                  {r.sub.split(' · ').slice(0, stacked ? 1 : undefined).map((part, j) => (
                    <tspan key={j} style={/_/.test(part) ? { fontFamily: 'var(--mono)', fontSize: 12.5 } : undefined}>
                      {j > 0 ? ` · ${part}` : part}
                    </tspan>
                  ))}
                </text>
              )}
              {ok && (
                <text className="num read" x={valueX} y={stacked ? rowTop + 17 : cy + 4.5} textAnchor="end" style={stacked ? HALO : undefined}>
                  {show(r.value)}
                </text>
              )}
              {ok && showCI && r.ci && (
                <text className="num" x={width} y={stacked ? rowTop + 35 : cy + 4.5} textAnchor="end" style={stacked ? HALO : undefined}>
                  {fmtCI(r.ci, digits)}
                </text>
              )}
              {ok && !off(r.value!) && r.ci && isNum(r.ci[0]) && isNum(r.ci[1]) && (
                <g stroke={r.color} strokeWidth={2} strokeLinecap="round">
                  <line x1={sxc(r.ci[0])} x2={sxc(r.ci[1])} y1={cy} y2={cy} />
                  {!off(r.ci[0]) && <line x1={sx(r.ci[0])} x2={sx(r.ci[0])} y1={cy - 5} y2={cy + 5} />}
                  {!off(r.ci[1]) && <line x1={sx(r.ci[1])} x2={sx(r.ci[1])} y1={cy - 5} y2={cy + 5} />}
                </g>
              )}
              {ok && !off(r.value!) && <circle cx={sx(r.value!)} cy={cy} r={5.5} fill={r.color} stroke="var(--chart-surface)" strokeWidth={2} />}
              {ok && off(r.value!) && (
                <g>
                  {/* off the scale: an edge marker says so; the value itself is in the readout column */}
                  <path
                    d={r.value! < lo ? `M${x0},${cy} l9,-6 l0,12 z` : `M${x1},${cy} l-9,-6 l0,12 z`}
                    fill={r.color}
                  />
                  <text x={r.value! < lo ? x0 + 14 : x1 - 14} y={cy + 4} textAnchor={r.value! < lo ? 'start' : 'end'} style={HALO}>
                    off scale
                  </text>
                </g>
              )}
              {!ok && (
                <text x={x0} y={cy + 5} style={{ fontSize: 14 }}>
                  no value
                </text>
              )}
              <rect
                className="hit"
                x={0}
                y={cy - rowH / 2}
                width={width}
                height={rowH}
                {...tip.bind(
                  <TipRows
                    title={r.label}
                    rows={[
                      ['Value', `${fmtNum(r.value, digits)}${unit ? ` ${unit}` : ''}`],
                      ...(r.ci ? ([['95% CI', `${fmtNum(r.ci[0], digits)} to ${fmtNum(r.ci[1], digits)}`]] as [ReactNode, ReactNode][]) : []),
                      ...(r.tip ?? []),
                    ]}
                  />,
                )}
              />
            </g>
          )
        })}
      </svg>
      {tip.node}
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
  height = 280,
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
  const left = 46
  const top = 10
  const bottom = 34
  const plotW = width - left - 8
  const band = plotW / Math.max(categories.length, 1)
  const gap = 2
  const barW = Math.max(4, Math.min(24, (band * 0.72 - gap * (series.length - 1)) / Math.max(series.length, 1)))
  const groupW = series.length * barW + (series.length - 1) * gap
  const y0 = height - bottom
  const sy = (v: number) => y0 - (Math.max(0, Math.min(v, max)) / max) * (y0 - top)
  const ticks = niceTicks(0, max, 4)
  return (
    <div ref={ref} style={{ width: '100%' }}>
      {series.length > 1 && (
        <div className="legend" style={{ marginBottom: 8 }}>
          {series.map((s) => (
            <span key={s.name}>
              <i className="swatch" style={{ background: s.color }} />
              {s.name}
            </span>
          ))}
        </div>
      )}
      <svg className="chart" width={width} height={height} role="img" aria-label={ariaLabel}>
        <g className="grid">
          {ticks.map((t) => (
            <line key={t} x1={left} x2={width - 8} y1={sy(t)} y2={sy(t)} />
          ))}
        </g>
        <g className="tick">
          {ticks.map((t) => (
            <text key={t} x={left - 6} y={sy(t) + 4} textAnchor="end">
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
                    {isNum(v) && <path className="mark" d={vBarPath(x, barW, y0, sy(v))} fill={s.color} />}
                    <rect
                      className="hit"
                      x={x - gap / 2}
                      y={top}
                      width={barW + gap}
                      height={y0 - top}
                      {...tip.bind(<TipRows title={`${c} · ${s.name}`} rows={[['Value', isNum(v) ? format(v) : 'not present']]} />)}
                    />
                  </g>
                )
              })}
              <text x={left + ci * band + band / 2} y={height - 10} textAnchor="middle">
                {band < 80 ? (SHORT_CLASS[c] ?? c) : c}
              </text>
            </g>
          )
        })}
        <line className="zero" x1={left} x2={width - 8} y1={y0} y2={y0} />
      </svg>
      {tip.node}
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
  return L > 0.18 ? '#111214' : '#ffffff'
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
  const [ref, width] = useWidth<HTMLDivElement>()
  const tip = useTooltip()
  // as wide as the longest row name needs, so the bars get the rest
  const lw = Math.min(190, width * 0.36, Math.max(...rows.map((r) => r.name.length), 1) * 8.4 + 6)
  const barH = 32
  const rowH = 50
  const x0 = lw + 10
  const plotW = width - x0 - 4
  const get = (r: (typeof rows)[number], i: number): number => {
    if (!r.values) return 0
    const v = Array.isArray(r.values) ? r.values[i] : r.values[classes[i].name]
    return isNum(v) ? v : 0
  }
  return (
    <div ref={ref} style={{ width: '100%' }}>
      <div className="legend" style={{ marginBottom: 10 }}>
        {classes.map((c) => (
          <span key={c.name}>
            <i className="swatch" style={{ background: c.color }} />
            {c.name}
          </span>
        ))}
      </div>
      <svg className="chart" width={width} height={rows.length * rowH} role="img" aria-label={ariaLabel}>
        {rows.map((r, ri) => {
          const y = ri * rowH + (rowH - barH) / 2
          const total = classes.reduce((s, _, i) => s + get(r, i), 0) || 1
          let x = x0
          return (
            <g key={r.name}>
              <text x={0} y={y + barH / 2 + 5} style={{ fill: 'var(--ink)', fontSize: 15 }}>
                {r.name.length > 26 ? `${r.name.slice(0, 25)}…` : r.name}
              </text>
              {classes.map((c, i) => {
                const share = get(r, i) / total
                const w = share * plotW
                const sx = x
                x += w
                if (w < 0.5) return null
                const inner = Math.max(0, w - 2)
                const label = fmtPct(share)
                const fits = inner > label.length * 8.5 + 14 // the text plus its 7px on both sides
                return (
                  <g key={c.name}>
                    <rect x={sx} y={y} width={inner} height={barH} rx={4} fill={c.color} />
                    {fits && (
                      <text x={sx + 7} y={y + barH / 2 + 4} style={{ fill: textOn(c.color), fontFamily: 'var(--font)', fontVariantNumeric: 'tabular-nums', fontSize: 13 }}>
                        {label}
                      </text>
                    )}
                    <rect
                      className="hit"
                      x={sx}
                      y={y}
                      width={w}
                      height={barH}
                      {...tip.bind(<TipRows title={`${r.name}`} rows={[[c.name, fmtPct(share, 1)]]} />)}
                    />
                  </g>
                )
              })}
            </g>
          )
        })}
      </svg>
      {tip.node}
    </div>
  )
}

// ================================================================ diverging bars (signed change per class)
export function DivergingBars({
  rows,
  ariaLabel,
}: {
  rows: { name: string; color: string; value: number | null; tip?: [ReactNode, ReactNode][] }[]
  ariaLabel: string
}) {
  const [ref, width] = useWidth<HTMLDivElement>()
  const tip = useTooltip()
  // names take the room they need, plus the width of a value printed left of a falling class's bar, so the two never meet
  const lw = 16 + Math.max(...rows.map((r) => r.name.length), 1) * 7.9 + (rows.some((r) => (r.value ?? 0) < 0) ? 58 : 0)
  const rowH = 40
  const barH = 22
  const x0 = lw + 8
  const x1 = width - 56
  const m = Math.max(0.01, ...rows.map((r) => Math.abs(r.value ?? 0)))
  const cx = (x0 + x1) / 2
  const sx = (v: number) => cx + (v / m) * ((x1 - x0) / 2)
  return (
    <div ref={ref} style={{ width: '100%' }}>
      <svg className="chart" width={width} height={rows.length * rowH + 6} role="img" aria-label={ariaLabel}>
        <line className="zero" x1={cx} x2={cx} y1={0} y2={rows.length * rowH + 6} />
        {rows.map((r, i) => {
          const y = i * rowH + (rowH - barH) / 2 + 3
          const v = r.value ?? 0
          return (
            <g key={r.name}>
              <rect x={0} y={y + barH / 2 - 5} width={10} height={10} rx={3} fill={r.color} />
              <text x={16} y={y + barH / 2 + 5} style={{ fill: 'var(--ink)', fontSize: 15 }}>
                {r.name}
              </text>
              {isNum(r.value) && <path d={hBarPath(cx + (v >= 0 ? 1 : -1), sx(v), y, barH)} fill={r.color} />}
              <text
                className="num"
                x={v >= 0 ? Math.max(sx(v), cx) + 6 : Math.min(sx(v), cx) - 6}
                y={y + barH / 2 + 4}
                textAnchor={v >= 0 ? 'start' : 'end'}
              >
                {fmtPp(r.value)}
              </text>
              <rect
                className="hit"
                x={0}
                y={i * rowH}
                width={width}
                height={rowH}
                {...tip.bind(<TipRows title={r.name} rows={[['Change', fmtPp(r.value, 2)], ...(r.tip ?? [])]} />)}
              />
            </g>
          )
        })}
      </svg>
      {tip.node}
    </div>
  )
}

// ================================================================ transition matrix (row-normalised heat table)
const SEQ = ['#cde2fb', '#b7d3f6', '#9ec5f4', '#86b6ef', '#6da7ec', '#5598e7', '#3987e5', '#2a6ed0', '#256abf', '#1c5cab', '#184f95', '#104281', '#0d366b']

export function seqColor(t: number, theme: 'dark' | 'light'): string {
  const ramp = theme === 'dark' ? [...SEQ].reverse() : SEQ
  const i = Math.max(0, Math.min(ramp.length - 1, Math.round(t * (ramp.length - 1))))
  return ramp[i]
}

/** Short column heads so five classes fit a phone; the full name stays on the abbr. */
const SHORT_CLASS: Record<string, string> = { Agriculture: 'Agri.', 'Bare Land': 'Bare' }

export function TransitionMatrix({
  classes,
  matrix,
  colors,
}: {
  classes: string[]
  matrix: number[][] // fractions of all pixels; rows = date 1
  colors: string[]
}) {
  const theme = useTheme()
  const tip = useTooltip()
  const rowSum = matrix.map((r) => r.reduce((a, b) => a + b, 0))
  return (
    <div className="table-wrap">
      <table className="table matrix" aria-label="Where each date-1 class went by date 2 (row percentages)">
        <thead>
          <tr>
            <th>From, to</th>
            {classes.map((c, j) => (
              <th key={c} className="num" scope="col">
                <span className="row gap-4" style={{ justifyContent: 'center' }}>
                  <i className="swatch" style={{ background: colors[j] }} aria-hidden />
                  <abbr title={c} style={{ textDecoration: 'none' }}>
                    {SHORT_CLASS[c] ?? c}
                  </abbr>
                </span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((r, i) => (
            <tr key={classes[i]}>
              <th scope="row" style={{ color: 'var(--ink)' }}>
                <span className="row gap-8">
                  <i className="swatch" style={{ background: colors[i] }} aria-hidden />
                  <span className="stack">
                    <span>{classes[i]}</span>
                    <span className="muted xs" style={{ fontWeight: 600 }}>
                      {fmtPct(rowSum[i], 1)} of pixels
                    </span>
                  </span>
                </span>
              </th>
              {r.map((v, j) => {
                const share = rowSum[i] > 0 ? v / rowSum[i] : 0
                const bg = rowSum[i] > 0 && share > 0.0005 ? seqColor(share, theme) : 'transparent'
                const fg = bg === 'transparent' ? 'var(--ink-3)' : textOn(bg)
                return (
                  <td
                    key={j}
                    className="cell"
                    style={{ background: bg, color: fg, fontWeight: i === j ? 600 : 400 }}
                    {...tip.bind(
                      <TipRows
                        title={`${classes[i]} → ${classes[j]}`}
                        rows={[
                          [`Share of ${classes[i]} at date 1`, fmtPct(share, 1)],
                          ['Share of all pixels', fmtPct(v, 2)],
                        ]}
                      />,
                    )}
                  >
                    {rowSum[i] > 0 ? fmtPct(share) : '—'}
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
      {tip.node}
    </div>
  )
}
