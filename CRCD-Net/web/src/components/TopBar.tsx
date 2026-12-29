import { Moon, Sun } from 'lucide-react'
import { useEffect, useRef } from 'react'
import { buildHash, type Navigate, type Page } from '../lib/router'
import type { Theme } from '../lib/theme'
import { preloadPage } from '../pages/load'

/** The six pages, in the order a visitor walks them: the study (one scene, two dates, many dates), the evidence, and
 *  last, outside the study, any place on Earth. `what` is each link's tooltip. */
export const PAGES_IN_ORDER: { page: Page; label: string; what: string }[] = [
  { page: 'overview', label: 'Home', what: 'What the project does and where its sites are' },
  { page: 'explorer', label: 'Explorer', what: 'One scene: cover it with a cloud and compare the fills' },
  { page: 'change', label: 'Change', what: 'Two dates: what changed on the ground' },
  { page: 'provenance', label: 'Provenance', what: 'Many dates: when a change began (rule-based, not evaluated)' },
  { page: 'results', label: 'Evaluation', what: 'The scores, each with its 95% interval' },
  { page: 'live', label: 'Any area', what: 'Pull images for any place on Earth (outside the study)' },
]

/** The mark: a print with the cloud-shaped gap filled in (the same drawing as favicon.svg). */
export function Logo({ size = 28 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden>
      <rect x=".5" y=".5" width="31" height="31" rx="2" fill="#fbfbf9" stroke="#171815" />
      <rect x="4" y="4" width="24" height="24" fill="#171815" />
      <path d="M11 21.5h11.2a4.1 4.1 0 0 0 .7-8.1 6.1 6.1 0 0 0-11.8-1.2A4.7 4.7 0 0 0 11 21.5z" fill="#4a8fe8" />
    </svg>
  )
}

/** The bar across the top: name, pages, theme. Below 900 px wide the pages become a scrolling row under the name. */
export function TopBar({ page, navigate, theme, onToggleTheme }: { page: Page; navigate: Navigate; theme: Theme; onToggleTheme: () => void }) {
  const next = theme === 'dark' ? 'light' : 'dark'
  const nav = useRef<HTMLElement>(null)
  // on a narrow screen the row scrolls: bring the current page to its middle (without moving the window)
  useEffect(() => {
    const el = nav.current
    const cur = el?.querySelector<HTMLElement>('[aria-current="page"]')
    if (!el || !cur || el.scrollWidth <= el.clientWidth) return
    el.scrollTo?.({ left: cur.offsetLeft - (el.clientWidth - cur.offsetWidth) / 2, behavior: 'auto' })
  }, [page])
  const go = (p: Page) => (e: React.MouseEvent) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return // a new tab or window, as the visitor asked
    e.preventDefault()
    navigate(p)
  }
  return (
    <header className="topbar">
      <div className="topbar-in">
        <a className="brand flare" href="#/" onClick={go('overview')} aria-label="CRCD-Net, home">
          <Logo />
          CRCD‑Net
        </a>
        <nav className="nav" aria-label="Pages" ref={nav}>
          <ul>
            {PAGES_IN_ORDER.map(({ page: p, label, what }) => (
              <li key={p}>
                <a
                  href={buildHash(p)}
                  title={what}
                  aria-current={page === p ? 'page' : undefined}
                  onPointerEnter={() => preloadPage(p)}
                  onFocus={() => preloadPage(p)}
                  onClick={go(p)}
                >
                  {label}
                </a>
              </li>
            ))}
          </ul>
        </nav>
        <button type="button" className="theme-switch" onClick={onToggleTheme} aria-label={`Switch to the ${next} theme`}>
          {theme === 'dark' ? <Sun size={17} strokeWidth={2} aria-hidden /> : <Moon size={17} strokeWidth={2} aria-hidden />}
          {theme === 'dark' ? 'Light' : 'Dark'}
        </button>
      </div>
    </header>
  )
}
