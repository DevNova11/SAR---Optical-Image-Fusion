import { cleanup, render, screen, waitFor } from '@testing-library/react'
import { lazy, Suspense } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { fetched, PageGuard } from './PageGuard'

const Broken = () => {
  throw new Error('no such field')
}
const Gone = () => lazy(fetched(() => Promise.reject<{ default: () => null }>(new TypeError('Failed to fetch dynamically imported module'))))

/** What the server hands out as the app's page now; null: it does not answer. */
function serves(script: string | null) {
  const ask = vi.fn(async () => {
    if (script === null) throw new TypeError('Failed to fetch')
    return new Response(`<script type="module" crossorigin src="${script}"></script>`)
  })
  vi.stubGlobal('fetch', ask)
  return ask
}

beforeEach(() => {
  vi.spyOn(console, 'error').mockImplementation(() => {}) // React reports every caught error there
  const own = document.createElement('script')
  own.setAttribute('type', 'module')
  own.setAttribute('src', './assets/index-Old1.js')
  document.head.append(own)
})
afterEach(() => {
  cleanup()
  document.head.querySelectorAll('script').forEach((s) => s.remove())
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('an error inside a page', () => {
  it('stays there, with its words, and is over at another address', async () => {
    const ask = serves('./assets/index-New2.js')
    const page = (at: string, broken: boolean) => (
      <>
        <nav>Menu</nav>
        <PageGuard at={at}>{broken ? <Broken /> : <p>Fine</p>}</PageGuard>
      </>
    )
    const { rerender } = render(page('a', true))
    expect(screen.getByRole('alert').textContent).toContain('It says: no such field')
    expect(screen.getByText('Menu')).toBeTruthy()
    rerender(page('b', false))
    expect(screen.queryByRole('alert')).toBeNull()
    expect(screen.getByText('Fine')).toBeTruthy()
    expect(ask).not.toHaveBeenCalled() // only missing code asks for the build
  })

  it('is no reason to reload by itself', () => {
    const reload = vi.fn()
    render(
      <PageGuard at="a" reload={reload}>
        <Broken />
      </PageGuard>,
    )
    expect(reload).not.toHaveBeenCalled()
    screen.getByRole('button', { name: 'Reload' }).click()
    expect(reload).toHaveBeenCalledTimes(1)
  })
})

describe('code that cannot be fetched', () => {
  const show = (reload: () => void) => {
    const Page = Gone()
    render(
      <Suspense fallback={null}>
        <PageGuard at="a" reload={reload}>
          <Page />
        </PageGuard>
      </Suspense>,
    )
  }

  it('takes the new build where the app was built again', async () => {
    const reload = vi.fn()
    serves('./assets/index-New2.js')
    show(reload)
    await waitFor(() => expect(reload).toHaveBeenCalledTimes(1))
    expect(screen.queryByRole('alert')).toBeNull() // nothing red flashes up before the reload
  })

  it('says so where the build is the same or the server is off', async () => {
    for (const script of ['./assets/index-Old1.js', null]) {
      const reload = vi.fn()
      serves(script)
      show(reload)
      await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('This page did not load.'))
      expect(reload).not.toHaveBeenCalled()
      cleanup()
    }
  })
})
