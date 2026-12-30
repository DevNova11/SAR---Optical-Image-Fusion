import { AlertTriangle, Check, ChevronRight, CircleAlert, Minus, Plus } from 'lucide-react'
import { Fragment, useEffect, useId, useRef, useState, type KeyboardEvent, type ReactNode } from 'react'
import { ApiError, type Aoi, type Split } from '../lib/api'
import { fmtPct, isNum, keepUnits, prettyAoi } from '../lib/format'
import { goTo } from '../lib/view'

export interface SegOption<T extends string> {
  value: T
  label: ReactNode
  disabled?: boolean
  title?: string
}

/** Keyboard of a radio group: the arrows move the choice past disabled options, and focus goes with it (or it would
 *  stay on the old option, now out of the tab order). */
export function radioKeys<T extends string>(options: { value: T; disabled?: boolean }[], value: T, onChange: (v: T) => void) {
  return (e: KeyboardEvent<HTMLDivElement>) => {
    const enabled = options.filter((o) => !o.disabled)
    const i = enabled.findIndex((o) => o.value === value)
    let next: { value: T } | undefined
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = enabled[(i + 1) % enabled.length]
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = enabled[(i <= 0 ? enabled.length : i) - 1]
    if (!next) return
    e.preventDefault()
    onChange(next.value)
    e.currentTarget.querySelectorAll<HTMLButtonElement>('[role="radio"]')[options.findIndex((o) => o.value === next.value)]?.focus()
  }
}

/** A table in a window of its own. Where the table is larger than the window, the Tab key reaches the window, the arrows
 *  scroll it, and a screen reader calls it by the table's caption, or by `label` where there is none. */
export function TableWrap({ label, tall, children }: { label?: string; tall?: boolean; children: ReactNode }) {
  const el = useRef<HTMLDivElement>(null)
  const [name, setName] = useState<string | null>(null) // null: all of the table shows
  useEffect(() => {
    const box = el.current
    if (!box || typeof ResizeObserver === 'undefined') return
    const watch = new ResizeObserver(() => {
      const more = box.scrollWidth > box.clientWidth + 1 || box.scrollHeight > box.clientHeight + 1
      setName(more ? (label ?? box.querySelector('caption')?.textContent ?? 'Table') : null)
    })
    watch.observe(box)
    if (box.firstElementChild) watch.observe(box.firstElementChild)
    return () => watch.disconnect()
  }, [label])
  return (
    <div ref={el} className={`table-wrap${tall ? ' tall' : ''}`} {...(name ? { tabIndex: 0, role: 'region', 'aria-label': name } : {})}>
      {children}
    </div>
  )
}

/** One of a few. Keyboard: arrows move, like a radio group. */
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
  return (
    <div
      className={`seg${size ? ' small' : ''}${fill ? ' fill' : ''}`}
      role="radiogroup"
      aria-label={label}
      onKeyDown={radioKeys(options, value, onChange)}
    >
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
            {o.label}
          </button>
        )
      })}
    </div>
  )
}

/** Any of a few: a checkbox with a name. `mark` is a swatch or label that comes before the name. */
export function Chip({
  pressed,
  onClick,
  children,
  mark,
  disabled,
  title,
}: {
  pressed: boolean
  onClick: () => void
  children: ReactNode
  mark?: ReactNode
  disabled?: boolean
  title?: string
}) {
  return (
    <button type="button" className="chip" aria-pressed={pressed} onClick={onClick} disabled={disabled} title={title}>
      <span className="check" aria-hidden>
        {pressed && <Check size={13} strokeWidth={3.2} />}
      </span>
      {mark}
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
      <span className="field-label">{label}</span>
      <div className="stepper" role="group" aria-label={label}>
        <button type="button" aria-label={`Decrease ${label}`} disabled={value <= min} onClick={() => onChange(Math.max(min, value - 1))}>
          <Minus size={16} strokeWidth={2.2} aria-hidden />
        </button>
        <span className="num" aria-live="polite">
          {value}
        </span>
        <button type="button" aria-label={`Increase ${label}`} disabled={value >= max} onClick={() => onChange(Math.min(max, value + 1))}>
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
export function SiteOptions({ aois }: { aois: Aoi[] }) {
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
              </option>
            ))}
          </optgroup>
        )
      })}
    </>
  )
}

/** Which split a site is in. The dot says it without colour: filled = scored, hollow = trained on. */
export function SplitBadge({ split }: { split: Split }) {
  return (
    <span className="split">
      <i className={`split-dot ${split}`} aria-hidden />
      {split === 'live' ? 'Live area' : `${splitName(split)} site`}
    </span>
  )
}

/** Said wherever a live area's results appear: it is outside the study, so nothing about it is evidence. `scores`:
 *  what they are on this page, from drawn clouds or a real one (Explorer), two dates' maps (Change) or all of its dates
 *  (Provenance: 'change'). */
export function LiveNote({ scores, right }: { scores?: 'synthetic' | 'real' | 'none' | 'change'; /** of the change shown in unseen regions, the share that was one */ right?: number | null }) {
  const what =
    scores === 'synthetic'
      ? 'Its scores are agreement with Dynamic World on drawn clouds: an illustration only.'
      : scores === 'real'
        ? 'Its scores compare each fill with a clear image taken some days apart, and with Dynamic World: an illustration only.'
        : scores === 'none'
          ? 'What the fills show under this cloud cannot be checked.'
          : scores === 'change'
            ? isNum(right)
              ? `In regions new to the network ${fmtPct(right, 0)} of the ground shown had changed.`
              : 'How often this page is right was measured on other sites.'
            : 'Its figures are agreement with Dynamic World: an illustration only.'
  return (
    <Callout tone="warn">
      <b>Outside the study.</b> This area was pulled from Earth Engine on request, never trained on and never evaluated. {what}
    </Callout>
  )
}

/** A boxed note. tone="warn" (ochre) is kept for data from outside the study (Any area, live areas). */
export function Callout({ children, tone }: { children: ReactNode; tone?: 'warn' }) {
  return (
    <div className={`callout${tone === 'warn' ? ' warn' : ''}`}>
      {tone === 'warn' && <AlertTriangle size={18} aria-hidden />}
      <div>{children}</div>
    </div>
  )
}

export function Spinner({ label }: { label?: string }) {
  return (
    <span className="wait" role="status">
      <span className="spinner" aria-hidden />
      {label && <span>{label}</span>}
    </span>
  )
}

/** The words for a failed request. The server's own text for a failure it did not expect is a programmer's
 *  ("RuntimeError: …"), so it follows a plain sentence. */
export function errorText(error: Error): string {
  return (error as { status?: number }).status === 500 ? `The server could not finish this. It says: ${error.message}` : error.message
}

/** The server understood and said no (a 4xx): asking again gets the same answer, unless something was only busy. */
const refused = (e: Error) => e instanceof ApiError && e.status >= 400 && e.status < 500 && ![408, 409, 429].includes(e.status)

export function ErrorNote({ error, onRetry }: { error: Error | null; onRetry?: () => void }) {
  if (!error) return null
  return (
    <div className="notice error" role="alert">
      <CircleAlert size={18} aria-hidden />
      <span className="grow">{errorText(error)}</span>
      {onRetry && !refused(error) && (
        <button type="button" className="btn small" onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  )
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="empty">
      <h3>{title}</h3>
      {children && <p>{children}</p>}
    </div>
  )
}

/** Show more. The content is made on the first opening (a closed table costs nothing) and stays afterwards; `note` is
 *  a quiet word after the name, e.g. how many rows are inside. `bare`: without the rules above and below. */
export function Disclosure({
  summary,
  note,
  children,
  defaultOpen = false,
  bare,
}: {
  summary: ReactNode
  note?: ReactNode
  children: ReactNode
  defaultOpen?: boolean
  bare?: boolean
}) {
  const [open, setOpen] = useState(defaultOpen)
  const [made, setMade] = useState(defaultOpen)
  const [settled, setSettled] = useState(defaultOpen) // open and at rest: focus rings and wide tables may show past the edge
  const id = useId()
  useEffect(() => {
    if (!open) return setSettled(false)
    const t = setTimeout(() => setSettled(true), 240)
    return () => clearTimeout(t)
  }, [open])
  const toggle = () => {
    if (open || made) return setOpen(!open)
    setMade(true)
    requestAnimationFrame(() => requestAnimationFrame(() => setOpen(true))) // laid out closed first, so it can open
  }
  return (
    <div className={`fold${bare ? ' bare' : ''}`}>
      <button type="button" className="fold-toggle" aria-expanded={open} aria-controls={id} onClick={toggle}>
        <ChevronRight size={18} strokeWidth={2.2} aria-hidden />
        <span>{summary}</span>
        {note && <small>{note}</small>}
      </button>
      {/* closed content leaves the tab order and the accessibility tree */}
      <div id={id} className={`fold-body${open ? ' open' : ''}${settled ? ' settled' : ''}`} inert={!open}>
        <div>
          <div>{made && children}</div>
        </div>
      </div>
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
          <span key={i} className="id">
            {idBreaks(part)}
          </span>
        ) : (
          part
        ),
      )}
    </>
  )
}

/** A run's ID that may break after an underscore or a slash, so that a narrow column does not leave its last letter alone. */
export function idBreaks(id: string): ReactNode {
  return id.split(/(?<=[_/])/).map((part, i) => (
    <Fragment key={i}>
      {i > 0 && <wbr />}
      {part}
    </Fragment>
  ))
}

/** Links in a sentence, "A, B, C". Each keeps its comma, so a line never starts with one. */
export function LinkList({ items }: { items: { key: string; label: string; onClick: () => void }[] }) {
  return (
    <>
      {items.map((x, i) => (
        <Fragment key={x.key}>
          <span className="nowrap">
            <button type="button" className="link" onClick={x.onClick}>
              {x.label}
            </button>
            {i < items.length - 1 && ','}
          </span>{' '}
        </Fragment>
      ))}
    </>
  )
}

/** "On this page": jumps to a section of a long page. Buttons, not links, because the hash is the app's router. The
 *  target takes focus, so the keyboard carries on from there. */
export function JumpNav({ items }: { items: { id: string; label: string }[] }) {
  const go = (id: string) => {
    const el = document.getElementById(id)
    if (!el) return
    goTo(el)
    el.setAttribute('tabindex', '-1')
    el.focus({ preventScroll: true })
  }
  return (
    <nav className="jump" aria-label="On this page">
      {items.map((x) => (
        <button key={x.id} type="button" className="link" onClick={() => go(x.id)}>
          {x.label}
        </button>
      ))}
    </nav>
  )
}

/** The sentence a viewer should leave with, plus the numbers behind it. Announced when it changes. */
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
      <p className={`claim${quiet ? ' quiet' : ''}`}>{typeof claim === 'string' ? keepUnits(claim) : claim}</p>
      {children}
    </section>
  )
}

/** The class colours of a land-cover map, with what a blank pixel means. */
export function ClassLegend({ classes, blank, label = 'Land-cover classes' }: { classes: { name: string; color: string }[]; blank?: string; label?: string }) {
  return (
    <ul className="legend" aria-label={label}>
      {classes.map((c) => (
        <li key={c.name}>
          <i className="swatch" style={{ background: c.color }} aria-hidden />
          {c.name}
        </li>
      ))}
      {blank && (
        <li>
          <i className="swatch blank" aria-hidden />
          {blank}
        </li>
      )}
    </ul>
  )
}

/** Keep a value from flickering: true only once `on` has been true for `ms`. */
export function useLate(on: boolean, ms = 250): boolean {
  const [late, setLate] = useState(false)
  const t = useRef<number | undefined>(undefined)
  useEffect(() => {
    if (!on) return setLate(false)
    t.current = window.setTimeout(() => setLate(true), ms)
    return () => window.clearTimeout(t.current)
  }, [on, ms])
  return late
}
