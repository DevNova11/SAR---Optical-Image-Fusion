// Pieces shared by the parts of the Provenance page.
import type { LegendEntry } from '../../lib/api'

/** A level of a map: its swatch, then its name (the colour never travels alone). */
export function Level({ id, legend, name }: { id: string; legend: LegendEntry[]; name?: string }) {
  const e = legend.find((x) => x.id === id)
  return (
    <span className="series">
      <i className="swatch" style={{ background: e?.color }} aria-hidden />
      {name ?? e?.label ?? id}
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
