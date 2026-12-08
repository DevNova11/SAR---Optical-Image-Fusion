import { ArrowLeftRight, ChartColumn, Earth, History, Moon, ScanEye, SquareDashedMousePointer, Sun, type LucideIcon } from 'lucide-react'
import { useEffect, useId, useRef } from 'react'
import type { Navigate, Page } from '../lib/router'
import { preloadPage } from '../pages/load'
import type { Theme } from '../lib/theme'

/** The stations of the console, grouped the way a visitor walks them: the study (one scene, two dates, many dates),
 *  the evidence, and last, outside the study, any place on Earth pulled live. Each carries a one-line readout of
 *  what happens there (shown as the link's tooltip). */
export type StationGroup = 'home' | 'study' | 'evidence' | 'outside'
export const GROUP_LABEL: Record<StationGroup, string | null> = {
  home: null,
  study: 'Study sites',
  evidence: 'Evidence',
  outside: 'Outside the study',
}
export const STATIONS: { page: Page; label: string; read: string; Icon: LucideIcon; group: StationGroup }[] = [
  { page: 'overview', label: 'Home', read: 'The study, its sites, its findings', Icon: Earth, group: 'home' },
  { page: 'explorer', label: 'Explorer', read: 'One scene: hide a cloud, compare the fills', Icon: ScanEye, group: 'study' },
  { page: 'change', label: 'Change', read: 'Two dates: land-cover change', Icon: ArrowLeftRight, group: 'study' },
  { page: 'provenance', label: 'Provenance', read: 'Many dates: rule-based screening, not evaluated', Icon: History, group: 'study' },
  { page: 'results', label: 'Evaluation', read: 'Every score with its 95% interval', Icon: ChartColumn, group: 'evidence' },
  { page: 'live', label: 'Any area', read: 'Draw a box anywhere and pull it live from Earth Engine', Icon: SquareDashedMousePointer, group: 'outside' },
]

/** The app icon: the night Earth on a dark tile, an orbit around it and the satellite on that orbit (the same
 *  mark as favicon.svg). */
export function Logo({ size = 30 }: { size?: number }) {
  const g = useId()
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden>
      <defs>
        <radialGradient id={g} cx="40%" cy="35%" r="70%">
          <stop offset="0" stopColor="#7cc4ff" />
          <stop offset=".55" stopColor="#1f5fbf" />
          <stop offset="1" stopColor="#071a3a" />
        </radialGradient>
      </defs>
      <rect width="64" height="64" rx="14" fill="#05070d" />
      <circle cx="32" cy="32" r="13" fill={`url(#${g})`} />
      <ellipse cx="32" cy="32" rx="25" ry="9" fill="none" stroke="#cfe6ff" strokeOpacity=".75" strokeWidth="2" transform="rotate(-24 32 32)" />
      <circle cx="53" cy="22" r="3" fill="#ffffff" />
    </svg>
  )
}

/** The station rail: brand, the stations in their groups, and at the foot the API lamp, the theme switch and the credit.
 *  Below 900 px wide the stylesheet turns it into a bar across the top with the stations in a scrolling row. */
export function Rail({
  page,
  navigate,
  theme,
  onToggleTheme,
  online,
}: {
  page: Page
  navigate: Navigate
  theme: Theme
  onToggleTheme: () => void
  online: boolean | null
}) {
  const nextTheme = theme === 'dark' ? 'light' : 'dark'
  // On a narrow screen the stations are one scrolling row; keep the current one in view when the page changes.
  const navRef = useRef<HTMLElement>(null)
  useEffect(() => {
    const cur = navRef.current?.querySelector<HTMLElement>('[aria-current="page"]')
    if (cur && typeof cur.scrollIntoView === 'function') cur.scrollIntoView({ block: 'nearest', inline: 'nearest' })
  }, [page])
  return (
    <header className="rail">
      <a
        className="brand"
        href="#/"
        onClick={(e) => {
          e.preventDefault()
          navigate('overview')
        }}
        aria-label="CRCD-Net, home"
      >
        <Logo size={34} />
        <span style={{ minWidth: 0 }}>
          <b>CRCD‑Net</b>
          <small>Radar fills optical cloud gaps</small>
        </span>
      </a>
      <nav aria-label="Stations" ref={navRef}>
        {(['home', 'study', 'evidence', 'outside'] as StationGroup[]).map((g) => (
          <div className="station-group" key={g}>
            {GROUP_LABEL[g] && <p className="station-group-label">{GROUP_LABEL[g]}</p>}
            <ul className="stations">
              {STATIONS.filter((s) => s.group === g).map(({ page: p, label, read, Icon }) => (
                <li key={p}>
                  <a
                    className="station"
                    href={p === 'overview' ? '#/' : `#/${p}`}
                    title={read}
                    aria-current={page === p ? 'page' : undefined}
                    onPointerEnter={() => preloadPage(p)}
                    onFocus={() => preloadPage(p)}
                    onClick={(e) => {
                      e.preventDefault()
                      navigate(p)
                    }}
                  >
                    <Icon size={18} strokeWidth={1.8} aria-hidden />
                    <span className="st-name">{label}</span>
                  </a>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </nav>
      <div className="rail-foot">
        <span className="lamp" role="status" title={online === null ? 'Checking the Flask API' : online ? 'The Flask API is reachable' : 'The Flask API is not reachable'}>
          <span className={`dot ${online ? 'ok' : online === false ? 'bad' : ''}`} aria-hidden />
          <span className="label">{online === null ? 'Connecting to the API' : online ? 'API online' : 'API offline'}</span>
        </span>
        <button type="button" className="rail-switch" onClick={onToggleTheme} aria-label={`Switch to the ${nextTheme} theme`}>
          {theme === 'dark' ? <Sun size={16} strokeWidth={1.9} aria-hidden /> : <Moon size={16} strokeWidth={1.9} aria-hidden />}
          <span>{theme === 'dark' ? 'Light theme' : 'Dark theme'}</span>
        </button>
        <p className="credit">SEM 3 IDP · Sentinel‑1 radar and Sentinel‑2 optical · the 7 test sites are withheld</p>
      </div>
    </header>
  )
}
