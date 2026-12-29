import { motion, useReducedMotion } from 'framer-motion'
import { AlertTriangle, Check, ChevronRight, Info, Minus, Plus } from 'lucide-react'
import { useId, useState, type ReactNode } from 'react'
import type { Aoi, Split } from '../lib/api'
import { SPLIT_COLORS } from '../lib/colors'
import { prettyAoi } from '../lib/format'
import { useTheme } from '../lib/theme'

export const spring = { type: 'spring', stiffness: 420, damping: 36, mass: 0.9 } as const
export const softSpring = { type: 'spring', stiffness: 220, damping: 28 } as const

export interface SegOption<T extends string> {
  value: T
  label: ReactNode
  disabled?: boolean
  title?: string
}

/** iOS segmented control; the raised thumb slides to the choice. Keyboard: arrows move, like a radio group. */
export function Segmented<T extends string>({
  options,
  value,
  onChange,
  label,
  size,
  fill,
}: {
  options: SegOption<T>[]
  value: T
  onChange: (v: T) => void
  label: string
  size?: 'small'
  fill?: boolean
}) {
  const id = useId()
  const enabled = options.filter((o) => !o.disabled)
  const onKey = (e: React.KeyboardEvent<HTMLDivElement>) => {
    const i = enabled.findIndex((o) => o.value === value)
    let next: SegOption<T>
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = enabled[(i + 1) % enabled.length]
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = enabled[(i - 1 + enabled.length) % enabled.length]
    else return
    e.preventDefault()
    onChange(next.value)
    // focus follows the selection, or it would stay on the old option (now out of the tab order)
    e.currentTarget.querySelectorAll<HTMLButtonElement>('[role="radio"]')[options.indexOf(next)]?.focus()
  }
  return (
    <div className={`seg${size ? ' small' : ''}${fill ? ' fill' : ''}`} role="radiogroup" aria-label={label} onKeyDown={onKey}>
      {options.map((o) => {
        const on = o.value === value
        return (
          <button
            key={o.value}
            type="button"
            role="radio"
            aria-checked={on}
            tabIndex={on ? 0 : -1}
            disabled={o.disabled}
            title={o.title}
            onClick={() => onChange(o.value)}
          >
            {on && <motion.span layoutId={`${id}-thumb`} className="thumb" transition={spring} />}
            <span>{o.label}</span>
          </button>
        )
      })}
    </div>
  )
}

export function Chip({
  pressed,
  onClick,
  children,
  color,
  disabled,
  title,
}: {
  pressed: boolean
  onClick: () => void
  children: ReactNode
  color?: string
  disabled?: boolean
  title?: string
}) {
  return (
    <button type="button" className="chip" aria-pressed={pressed} onClick={onClick} disabled={disabled} title={title}>
      <span className="check" style={pressed && color ? { background: color } : undefined}>
        {pressed && <Check size={12} strokeWidth={3} />}
      </span>
      {children}
    </button>
  )
}

export function Slider({
  label,
  value,
  min,
  max,
  step,
  onChange,
  format,
}: {
  label: string
  value: number
  min: number
  max: number
  step: number
  onChange: (v: number) => void
  format: (v: number) => string
}) {
  const id = useId()
  const pct = ((value - min) / (max - min)) * 100
  return (
    <div className="field">
      <label className="field-label" htmlFor={id}>
        <span>{label}</span>
        <span className="num">{format(value)}</span>
      </label>
      <input
        id={id}
        className="range"
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        aria-valuetext={format(value)}
        onChange={(e) => onChange(Number(e.target.value))}
        style={{ ['--pct' as string]: `${pct}%` }}
      />
    </div>
  )
}

export function Stepper({
  label,
  value,
  min,
  max,
  onChange,
}: {
  label: string
  value: number
  min: number
  max: number
  onChange: (v: number) => void
}) {
  return (
    <div className="field">
      <span className="field-label">
        <span>{label}</span>
      </span>
      <div className="stepper" role="group" aria-label={label}>
        <button type="button" aria-label={`Decrease ${label}`} onClick={() => onChange(Math.max(min, value - 1))}>
          <Minus size={16} strokeWidth={2.2} aria-hidden />
        </button>
        <span className="num" aria-live="polite">
          {value}
        </span>
        <button type="button" aria-label={`Increase ${label}`} onClick={() => onChange(Math.min(max, value + 1))}>
          <Plus size={16} strokeWidth={2.2} aria-hidden />
        </button>
      </div>
    </div>
  )
}

export function splitName(split: Split): string {
  return split === 'val' ? 'Validation' : split === 'train' ? 'Training' : split === 'live' ? 'Live area' : 'Unassigned'
}

const GROUPS: { split: Split; label: string }[] = [
  { split: 'val', label: 'Validation' },
  { split: 'train', label: 'Training' },
  { split: 'unassigned', label: 'Other' },
  { split: 'live', label: 'Live areas (outside the study)' },
]

/** The <optgroup>s of a site <select>: validation, training, other, then live areas, each only when it has sites. */
export function SiteOptions({ aois, detail }: { aois: Aoi[]; detail?: (a: Aoi) => string }) {
  return (
    <>
      {GROUPS.map(({ split, label }) => {
        const items = aois.filter((a) => a.split === split)
        if (!items.length) return null
        return (
          <optgroup key={split} label={`${label} (${items.length})`}>
            {items.map((a) => (
              <option key={a.aoi} value={a.aoi}>
                {prettyAoi(a.aoi)}
                {detail ? ` · ${detail(a)}` : ''}
              </option>
            ))}
          </optgroup>
        )
      })}
    </>
  )
}

/** Said wherever a live area's results appear: it is outside the study, so nothing about it is evidence. */
/** What a live area's scores are on this page: synthetic clouds (Explorer), a real cloud against a clear date some
 *  days apart (Explorer, real mode), or two dates' maps (Change, Provenance). */
export function LiveNote({ scores }: { scores?: 'synthetic' | 'real' }) {
  const what =
    scores === 'synthetic'
      ? 'Its scores are agreement with Dynamic World on synthetic clouds, an illustration only.'
      : scores === 'real'
        ? 'Its scores compare each fill with a clear image taken some days apart, and with Dynamic World: an illustration only.'
        : 'Its figures are agreement with Dynamic World, an illustration only.'
  return (
    <div className="live-note">
      <Callout tone="warn">
        <b>Live area, outside the study.</b> Pulled from Earth Engine on request: never trained on, never in the evaluation. {what}
      </Callout>
    </div>
  )
}

export function SplitBadge({ split }: { split: Split }) {
  const theme = useTheme()
  return (
    <span className="badge">
      <span className="swatch" style={{ background: SPLIT_COLORS[theme][split] }} />
      {splitName(split)}
    </span>
  )
}

/** A boxed note. tone="warn" (amber, warning glyph) is kept for two things only: results that were never evaluated
 *  (Provenance's rule-based screening) and data from outside the study (Any area, live areas), plus empty or
 *  failed states. A standing note about how to read a number uses Caveat instead. */
export function Callout({ children, tone = 'info' }: { children: ReactNode; tone?: 'info' | 'warn' }) {
  return (
    <div className={`callout ${tone === 'warn' ? 'warn' : ''}`}>
      {tone === 'warn' ? <AlertTriangle size={17} /> : <Info size={17} />}
      <div>{children}</div>
    </div>
  )
}

export function Spinner({ label }: { label?: string }) {
  return (
    <span className="row gap-8" role="status">
      <span className="spinner" aria-hidden />
      {label && <span className="small muted">{label}</span>}
    </span>
  )
}

export function ErrorNote({ error, onRetry }: { error: Error | null; onRetry?: () => void }) {
  if (!error) return null
  return (
    <div className="notice error row gap-12 wrap" role="alert">
      <span className="grow">{error.message}</span>
      {onRetry && (
        <button className="btn small" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  )
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="empty stack gap-8" style={{ alignItems: 'flex-start' }}>
      <div className="title-s">{title}</div>
      {children && <div className="small muted">{children}</div>}
    </div>
  )
}

/** A disclosure with a spring height animation. */
export function Disclosure({ summary, children, defaultOpen = false }: { summary: ReactNode; children: ReactNode; defaultOpen?: boolean }) {
  const [open, setOpen] = useState(defaultOpen)
  const id = useId()
  const reduce = useReducedMotion()
  return (
    <div>
      <button
        type="button"
        className="btn small disclosure-toggle"
        aria-expanded={open}
        aria-controls={id}
        onClick={() => setOpen((o) => !o)}
      >
        <motion.span animate={{ rotate: open ? 90 : 0 }} transition={spring} style={{ display: 'inline-grid' }} aria-hidden>
          <ChevronRight size={16} strokeWidth={2.2} />
        </motion.span>
        {summary}
      </button>
      <motion.div
        id={id}
        initial={false}
        animate={{ height: open ? 'auto' : 0, opacity: open ? 1 : 0 }}
        transition={reduce ? { duration: 0 } : softSpring}
        style={{ overflow: 'hidden' }}
        // closed content leaves the tab order and the accessibility tree
        inert={!open}
      >
        <div style={{ paddingTop: 10 }}>{children}</div>
      </motion.div>
    </div>
  )
}

const ID_WORD = /([A-Za-z0-9]+(?:_[A-Za-z0-9]+)+)/

/** A label with its run IDs and checkpoints ("No fill − Fusion e01_crcdnet_v2") set in the system mono. */
export function WithIds({ text }: { text: string }) {
  return (
    <>
      {text.split(ID_WORD).map((part, i) =>
        i % 2 ? (
          <span key={i} className="mono">
            {part}
          </span>
        ) : (
          part
        ),
      )}
    </>
  )
}

/** "Fig. 2  Same scene, three ways": the number lets a presenter point the room at it. */
export function FigTitle({ n, children, small, id }: { n: number | string; children: ReactNode; small?: boolean; id?: string }) {
  const H = small ? 'h3' : 'h2'
  return (
    <H id={id} className={`fig-title${small ? ' small' : ''}`}>
      <span className="fig-no">Fig. {n}</span>
      {children}
    </H>
  )
}

/** "On this page": jumps to a figure on a long page. Buttons, not links, because the hash is the app's router. The
 *  target takes focus, so the keyboard carries on from there. */
export function JumpNav({ items }: { items: { id: string; label: string }[] }) {
  const reduce = useReducedMotion()
  const go = (id: string) => {
    const el = document.getElementById(id)
    if (!el) return
    el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' })
    el.setAttribute('tabindex', '-1')
    el.focus({ preventScroll: true })
  }
  return (
    <nav className="jump-nav" aria-label="On this page">
      <span className="jump-label">On this page</span>
      {items.map((x) => (
        <button key={x.id} type="button" className="btn link" onClick={() => go(x.id)}>
          {x.label}
        </button>
      ))}
    </nav>
  )
}

/** The takeaway tile: one sentence a viewer should leave with, plus the numbers behind it. */
export function Takeaway({
  claim,
  quiet,
  children,
  label = 'Takeaway',
}: {
  claim: ReactNode
  quiet?: boolean
  children?: ReactNode
  label?: string
}) {
  return (
    <section className="takeaway" aria-label={label} aria-live="polite">
      <p className={`claim${quiet ? ' quiet' : ''}`}>{claim}</p>
      {children}
    </section>
  )
}

/** The standing caveat, a grey note with an info glyph: how to read the numbers on a page (synthetic clouds,
 *  agreement with Dynamic World, validation split). One per page; "not evaluated" and "outside the study" use a
 *  warn Callout instead. */
export function Caveat({ children }: { children: ReactNode }) {
  return (
    <aside className="caveat">
      <Info size={17} aria-hidden />
      <div>{children}</div>
    </aside>
  )
}

/** The one caveat every land-cover number carries. */
export function DwCaveat({ scene = false, real = false }: { scene?: boolean; real?: boolean }) {
  return (
    <Caveat>
      <b>Agreement with Dynamic World, not ground truth.</b>
      {scene && real
        ? ' One scene and one real cloud illustrate, scored against a clear image of another date; the evaluated numbers are on the Evaluation page.'
        : scene
        ? ' One scene and one synthetic cloud illustrate; the evaluated numbers are on the Evaluation page.'
        : ' Dynamic World labels come from a pretrained model. Clouds are synthetic unless marked real, so fills are checked against the real cloud‑free image.'}
    </Caveat>
  )
}
