import type { Page } from '../lib/router'

/** Each page's chunk. React.lazy (App.tsx) and the menu's preload share these loaders, and a module is fetched only
 *  once, so a page whose link was hovered or focused renders at once when it is opened. */
export const PAGE_LOADERS = {
  overview: () => import('./Overview'),
  live: () => import('./LiveArea'),
  explorer: () => import('./Explorer'),
  provenance: () => import('./Provenance'),
  change: () => import('./Change'),
  results: () => import('./Results'),
} satisfies Record<Page, () => Promise<unknown>>

/** A preloader that starts each page's fetch at most once; a failed fetch (offline) may be tried again later. */
export function makePreloader(loaders: Record<Page, () => Promise<unknown>>): (page: Page) => void {
  const started = new Set<Page>()
  return (page) => {
    if (started.has(page)) return
    started.add(page)
    loaders[page]().catch(() => started.delete(page))
  }
}

/** Start fetching a page's code ahead of the click (menu links call this on pointer enter and on focus). */
export const preloadPage = makePreloader(PAGE_LOADERS)
