// Pieces shared by the parts of the Provenance page.
import type { LegendEntry } from '../../lib/api'

/** A rule-based priority level: its swatch, then its name (the colour never travels alone). */
export function PriorityLabel({ level, legend }: { level: string; legend: LegendEntry[] }) {
  const e = legend.find((x) => x.id === level)
  return (
    <span className="series">
      <i className="swatch" style={{ background: e?.color }} aria-hidden />
      {e?.label ?? level}
    </span>
  )
}

/** Save text as a file in the browser. */
export function download(name: string, text: string, type: string) {
  const url = URL.createObjectURL(new Blob([text], { type }))
  const a = document.createElement('a')
  a.href = url
  a.download = name
  document.body.appendChild(a)
  a.click()
  a.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
