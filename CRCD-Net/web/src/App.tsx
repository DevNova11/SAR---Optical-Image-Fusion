import { MotionConfig } from 'framer-motion'
import { lazy, Suspense, useEffect, useMemo, useRef } from 'react'
import { Rail } from './components/TopBar'
import { api } from './lib/api'
import { registerAoiNames } from './lib/format'
import { DataContext, useAsync, type AppData } from './lib/data'
import { useRoute, type Page } from './lib/router'
import { ThemeContext, useThemeState } from './lib/theme'
import { PAGE_LOADERS } from './pages/load'
import { Spinner } from './components/ui'

// Each page is its own chunk, fetched when it is first opened (or when its menu link is hovered or focused, see
// pages/load.ts), so the first screen does not wait for the code of the other five (charts, the provenance engine's
// viewer, the Earth Engine pull form, MapLibre).
const Overview = lazy(() => PAGE_LOADERS.overview().then((m) => ({ default: m.Overview })))
const LiveArea = lazy(() => PAGE_LOADERS.live().then((m) => ({ default: m.LiveArea })))
const Explorer = lazy(() => PAGE_LOADERS.explorer().then((m) => ({ default: m.Explorer })))
const Provenance = lazy(() => PAGE_LOADERS.provenance().then((m) => ({ default: m.Provenance })))
const Change = lazy(() => PAGE_LOADERS.change().then((m) => ({ default: m.Change })))
const Results = lazy(() => PAGE_LOADERS.results().then((m) => ({ default: m.Results })))

const PAGE_TITLE: Record<Page, string> = {
  overview: 'Home',
  live: 'Any area',
  explorer: 'Explorer',
  provenance: 'Provenance',
  change: 'Change',
  results: 'Evaluation',
}

export default function App() {
  const [theme, toggleTheme] = useThemeState()
  const [route, navigate] = useRoute()
  const meta = useAsync((s) => api.meta(s), [])
  const aois = useAsync(async (s) => {
    const r = await api.aois(s)
    registerAoiNames(r.aois.map((a) => a.aoi)) // before the list renders, so every label is unique from the start
    return r
  }, [])
  const results = useAsync((s) => api.results(s), [])
  const data = useMemo<AppData>(() => ({ meta, aois, results }), [meta, aois, results])
  const online = meta.loading ? null : !meta.error || (meta.error as { status?: number }).status === 503

  // A hash change keeps the window's scroll position, so a new page would open part way down. Only a page change
  // resets it: changing a site or a date inside one page keeps the reader where they are.
  // It also names the page in the window title and moves focus to the new page, so a keyboard or screen-reader
  // user is not left on <body> after a button changes the page.
  const mainRef = useRef<HTMLElement>(null)
  const first = useRef(true)
  useEffect(() => {
    window.scrollTo(0, 0)
    document.title = `${PAGE_TITLE[route.page]} · CRCD-Net`
    if (first.current) {
      first.current = false
      return
    }
    mainRef.current?.focus({ preventScroll: true })
  }, [route.page])

  let page
  switch (route.page) {
    case 'live':
      page = <LiveArea navigate={navigate} />
      break
    case 'explorer':
      page = <Explorer params={route.params} navigate={navigate} />
      break
    case 'provenance':
      page = <Provenance params={route.params} navigate={navigate} />
      break
    case 'change':
      page = <Change params={route.params} navigate={navigate} />
      break
    case 'results':
      page = <Results />
      break
    default:
      page = <Overview navigate={navigate} initialAoi={route.params.aoi} />
  }

  return (
    <ThemeContext.Provider value={theme}>
      <DataContext.Provider value={data}>
        <MotionConfig reducedMotion="user">
          <div className="shell">
            <Rail page={route.page} navigate={navigate} theme={theme} onToggleTheme={toggleTheme} online={online} />
            <div className="workspace">
              {meta.error && (
                <div className="page" style={{ paddingBottom: 0 }}>
                  <div className="notice error" role="alert">
                    The API is not reachable ({meta.error.message}). Start it from the CRCD‑Net folder with{' '}
                    <span className="mono">python -m flask --app app run --port 5000</span>, then reload.
                  </div>
                </div>
              )}
              {/* no page transition: content is visible the moment it renders, never gated on an animation */}
              <main key={route.page} ref={mainRef} tabIndex={-1} style={{ outline: 'none' }}>
                <Suspense
                  fallback={
                    <div className="page">
                      <Spinner label="Loading the page..." />
                    </div>
                  }
                >
                  {page}
                </Suspense>
              </main>
            </div>
          </div>
        </MotionConfig>
      </DataContext.Provider>
    </ThemeContext.Provider>
  )
}
