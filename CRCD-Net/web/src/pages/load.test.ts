import { describe, expect, it, vi, type Mock } from 'vitest'
import type { Page } from '../lib/router'
import { makePreloader } from './load'

const loaders = (impl: () => Promise<unknown>) => {
  const fns = Object.fromEntries(
    (['overview', 'live', 'explorer', 'provenance', 'change', 'results'] as Page[]).map((p) => [p, vi.fn<() => Promise<unknown>>(impl)]),
  ) as Record<Page, Mock<() => Promise<unknown>>>
  return fns
}

describe('makePreloader', () => {
  it('starts each page fetch once, however often the link is hovered or focused', () => {
    const l = loaders(() => Promise.resolve({}))
    const preload = makePreloader(l)
    preload('explorer')
    preload('explorer')
    preload('results')
    expect(l.explorer).toHaveBeenCalledTimes(1)
    expect(l.results).toHaveBeenCalledTimes(1)
    expect(l.change).not.toHaveBeenCalled()
  })

  it('tries again after a failed fetch', async () => {
    const l = loaders(() => Promise.reject(new Error('offline')))
    const preload = makePreloader(l)
    preload('change')
    await Promise.resolve()
    await Promise.resolve()
    preload('change')
    expect(l.change).toHaveBeenCalledTimes(2)
  })
})
