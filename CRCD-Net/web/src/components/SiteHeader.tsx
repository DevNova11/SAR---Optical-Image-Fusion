import type { ReactNode } from 'react'
import type { Aoi } from '../lib/api'
import { bboxKm, fmtLat, fmtLon, fmtSides, prettyAoi } from '../lib/format'
import { SiteOptions, SplitBadge } from './ui'

/** The site picker of every study-site page: the same option text everywhere (validation sites first, grouped by
 *  split), and a disabled last line saying how many test sites are left out. */
export function SiteSelect({
  aois,
  value,
  onChange,
  withheld,
}: {
  aois: Aoi[]
  value: string
  onChange: (aoi: string) => void
  withheld?: number
}) {
  return (
    <select className="select" aria-label="Site" value={value} onChange={(e) => onChange(e.target.value)}>
      <SiteOptions aois={aois} />
      {withheld ? <option disabled>{withheld} test sites not shown</option> : null}
    </select>
  )
}

/** The header of a study-site page (Explorer, Change, Provenance): the site's name, its split, place and size on the
 *  left, the site picker on the right, an optional note (Provenance's "not evaluated"), then the page's own controls. */
export function SiteHeader({ aoi, site, note, children }: { aoi: Aoi; site: ReactNode; note?: ReactNode; children?: ReactNode }) {
  const km = bboxKm(aoi.bounds)
  return (
    <header className="site-head">
      <div>
        <h1>{prettyAoi(aoi.aoi)}</h1>
        <p className="site-head-sub">
          <SplitBadge split={aoi.split} />
          {aoi.center && (
            <span>
              {fmtLat(aoi.center[0], 3)}, {fmtLon(aoi.center[1], 3)}
            </span>
          )}
          {km && (
            <span>{fmtSides(km[0], km[1])}</span>
          )}
        </p>
      </div>
      <label className="field site-head-site">
        <span className="field-label">Site</span>
        {site}
      </label>
      {note && <div className="site-head-note">{note}</div>}
      {children && <div className="site-head-controls">{children}</div>}
    </header>
  )
}
