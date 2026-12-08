import type { ReactNode } from 'react'
import type { Aoi } from '../lib/api'
import { prettyAoi } from '../lib/format'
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

/** The header of a study-site page (Explorer, Change, Provenance), one pattern for all three: the site's name and
 *  split with one line under it on the left, the labelled site picker on the right, an optional note across the full
 *  width (Provenance's "not evaluated" caveat, read before its Run button), then the page's own labelled controls in
 *  one row, closed by a hairline. */
export function SiteHeader({
  aoi,
  sub,
  site,
  note,
  children,
}: {
  aoi: Aoi
  sub: ReactNode
  site: ReactNode
  note?: ReactNode
  children?: ReactNode
}) {
  return (
    <header className="site-head">
      <div className="site-head-title">
        <div className="row gap-12 wrap">
          <h1 className="site-name">{prettyAoi(aoi.aoi)}</h1>
          <SplitBadge split={aoi.split} />
        </div>
        <p className="site-head-sub">{sub}</p>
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
