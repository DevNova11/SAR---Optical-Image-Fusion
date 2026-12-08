import { MotionConfig } from 'framer-motion'
import { useEffect, useMemo } from 'react'
import { Rail } from './components/TopBar'
import { api } from './lib/api'
import { registerAoiNames } from './lib/format'
import { DataContext, useAsync, type AppData } from './lib/data'
import { useRoute } from './lib/router'
import { ThemeContext, useThemeState } from './lib/theme'
import { Change } from './pages/Change'
import { Explorer } from './pages/Explorer'
import { LiveArea } from './pages/LiveArea'
import { Overview } from './pages/Overview'
import { Provenance } from './pages/Provenance'
import { Results } from './pages/Results'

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
  useEffect(() => {
    window.scrollTo(0, 0)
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
              <main key={route.page}>{page}</main>
            </div>
          </div>
        </MotionConfig>
      </DataContext.Provider>
    </ThemeContext.Provider>
  )
}
