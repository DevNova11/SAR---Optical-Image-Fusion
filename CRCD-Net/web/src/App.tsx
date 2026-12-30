import { lazy, Suspense, useDeferredValue, useEffect, useLayoutEffect, useMemo, useRef } from 'react'
import { fetched, PageGuard } from './components/PageGuard'
import { TooltipHost } from './components/Tooltip'
import { TopBar } from './components/TopBar'
import { Spinner } from './components/ui'
import { api } from './lib/api'
import { DataContext, useAsync, type AppData } from './lib/data'
import { registerAoiNames } from './lib/format'
import { arriveAt } from './lib/place'
import { PAGES, useRoute, type Page } from './lib/router'
import { ThemeContext, useThemeState } from './lib/theme'
import { printPage } from './lib/view'
import { PAGE_LOADERS, preloadPage } from './pages/load'

// Each page is its own chunk: the first screen does not wait for the code of the other five. The rest are fetched
// once the browser is idle (below), or as soon as a menu link is hovered or focused (pages/load.ts).
const Overview = lazy(fetched(() => PAGE_LOADERS.overview().then((m) => ({ default: m.Overview }))))
const LiveArea = lazy(fetched(() => PAGE_LOADERS.live().then((m) => ({ default: m.LiveArea }))))
const Explorer = lazy(fetched(() => PAGE_LOADERS.explorer().then((m) => ({ default: m.Explorer }))))
const Provenance = lazy(fetched(() => PAGE_LOADERS.provenance().then((m) => ({ default: m.Provenance }))))
const Change = lazy(fetched(() => PAGE_LOADERS.change().then((m) => ({ default: m.Change }))))
const Results = lazy(fetched(() => PAGE_LOADERS.results().then((m) => ({ default: m.Results }))))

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
  // A new page is made in the background while the old one stays on screen, so there is no blank or spinner between
  // them; the bar marks the new page at once. A change of site or date inside a page is not held back.
  const settled = useDeferredValue(route)
  const { page, params } = settled.page === route.page ? route : settled

  const meta = useAsync((s) => api.meta(s), [])
  const aois = useAsync(async (s) => {
    const r = await api.aois(s)
    registerAoiNames(r.aois.map((a) => a.aoi)) // before the list renders, so every label is unique from the start
    return r
  }, [])
  const results = useAsync((s) => api.results(s), [])
  const data = useMemo<AppData>(() => ({ meta, aois, results }), [meta, aois, results])
  const offline = !!meta.error && (meta.error as { status?: number }).status !== 503

  useEffect(() => {
    const rest = () => PAGES.forEach(preloadPage)
    if (typeof window.requestIdleCallback !== 'function') {
      const t = window.setTimeout(rest, 2500)
      return () => window.clearTimeout(t)
    }
    const id = window.requestIdleCallback(rest, { timeout: 6000 })
    return () => window.cancelIdleCallback(id)
  }, [])

  // A new page opens at its top, or on the way back where one left it (place.ts), before it is painted. A change of
  // site or date inside a page keeps the reader where they are.
  // It also names the page in the window title and moves focus to the new page, so a keyboard or screen-reader
  // user is not left on <body> after a button changes the page.
  const mainRef = useRef<HTMLElement>(null)
  const first = useRef(true)
  useLayoutEffect(() => {
    document.title = page === 'overview' ? 'CRCD-Net · Fill the gaps that clouds leave' : `${PAGE_TITLE[page]} · CRCD-Net`
    arriveAt(page)
    if (first.current) first.current = false
    else mainRef.current?.focus({ preventScroll: true })
  }, [page])

  let view
  switch (page) {
    case 'live':
      view = <LiveArea initialAoi={params.aoi} navigate={navigate} />
      break
    case 'explorer':
      view = <Explorer params={params} navigate={navigate} />
      break
    case 'provenance':
      view = <Provenance params={params} navigate={navigate} />
      break
    case 'change':
      view = <Change params={params} navigate={navigate} />
      break
    case 'results':
      view = <Results />
      break
    default:
      view = <Overview navigate={navigate} initialAoi={params.aoi} />
  }

  return (
    <ThemeContext.Provider value={theme}>
      <DataContext.Provider value={data}>
        <div className="shell">
          <button type="button" className="skip" onClick={() => mainRef.current?.focus()}>
            Skip to the page
          </button>
          <TopBar page={route.page} navigate={navigate} theme={theme} onToggleTheme={toggleTheme} />
          {offline && (
            <div className="offline">
              <div className="notice error" role="alert">
                <div>
                  <b>The server is not answering.</b> Start it from the CRCD‑Net folder with{' '}
                  <span className="id">python app.py</span>, then reload this page.
                </div>
              </div>
            </div>
          )}
          {/* outside the keyed <main>, so a page whose code is still loading keeps the old one instead of this */}
          <Suspense
            fallback={
              <main className="page">
                <Spinner label="Loading" />
              </main>
            }
          >
            <main key={page} ref={mainRef} tabIndex={-1}>
              <PageGuard at={`${page} ${JSON.stringify(params)}`}>{view}</PageGuard>
            </main>
          </Suspense>
          <footer className="site-foot">
            <div className="site-foot-in">
              <p>
                CRCD‑Net is a student research project (SEM 3 IDP). Radar and optical images: contains modified Copernicus Sentinel data.
                Land‑cover labels: Dynamic World by Google and WRI, CC BY 4.0.
              </p>
              <p>
                {meta.data ? `${meta.data.counts.test_withheld} test sites` : 'The test sites'} are kept out of this app; only their pooled
                scores are quoted. Basemap: Esri, Maxar, Earthstar Geographics and the GIS User Community.
              </p>
              <button type="button" className="link" onClick={() => void printPage()}>
                Print this page or save it as a PDF
              </button>
            </div>
          </footer>
          <TooltipHost />
        </div>
      </DataContext.Provider>
    </ThemeContext.Provider>
  )
}
