// A tiny hash router: #/explorer?aoi=telangana_rural&date=2020-02-01. Hash routes work from the Vite dev server,
// from Flask's /app/ and from a static file server alike, with no server-side rewrite rules.
import { useCallback, useEffect, useState } from 'react'
import { turnTo } from './place'

export const PAGES = ['overview', 'live', 'explorer', 'provenance', 'change', 'results'] as const
export type Page = (typeof PAGES)[number]

/** What somebody may type who goes by the menu, where the page of results is called Evaluation. */
const ALSO: Record<string, Page> = { evaluation: 'results' }

export interface Route {
  page: Page
  params: Record<string, string>
}

export function parseHash(hash: string): Route {
  const raw = hash.replace(/^#\/?/, '')
  const [path, query = ''] = raw.split('?')
  const name = path.split('/')[0]
  const page: Page = (PAGES as readonly string[]).includes(name) ? (name as Page) : (ALSO[name] ?? 'overview')
  const params: Record<string, string> = {}
  new URLSearchParams(query).forEach((v, k) => {
    params[k] = v
  })
  return { page, params }
}

export function buildHash(page: Page, params: Record<string, string | undefined | null> = {}): string {
  const q = new URLSearchParams()
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== null && v !== '') q.set(k, v)
  const qs = q.toString()
  return `#/${page === 'overview' ? '' : page}${qs ? `?${qs}` : ''}`
}

export type Navigate = (page: Page, params?: Record<string, string | undefined | null>, replace?: boolean) => void

export function useRoute(): [Route, Navigate] {
  const [route, setRoute] = useState<Route>(() => parseHash(window.location.hash))
  useEffect(() => {
    const on = () => {
      const to = parseHash(window.location.hash)
      turnTo(to.page)
      setRoute(to)
    }
    window.addEventListener('hashchange', on)
    return () => window.removeEventListener('hashchange', on)
  }, [])
  const navigate = useCallback<Navigate>((page, params = {}, replace = false) => {
    const h = buildHash(page, params)
    if (h === window.location.hash) return
    if (replace) {
      window.history.replaceState(window.history.state, '', h) // the entry stays the same one (place.ts)
      setRoute(parseHash(h))
    } else {
      window.location.hash = h
    }
  }, [])
  return [route, navigate]
}
