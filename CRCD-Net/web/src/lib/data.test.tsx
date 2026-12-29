import { act, cleanup, renderHook, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { useAsync } from './data'

afterEach(cleanup)

describe('answers kept for the tab', () => {
  it('are there at once when a page is opened again, and reload asks again', async () => {
    let n = 0
    const ask = vi.fn(async () => ++n)
    const first = renderHook(() => useAsync(ask, [], 'kept-1'))
    expect(first.result.current.loading).toBe(true)
    await waitFor(() => expect(first.result.current.data).toBe(1))
    first.unmount()

    const again = renderHook(() => useAsync(ask, [], 'kept-1'))
    expect(again.result.current).toMatchObject({ data: 1, loading: false }) // from the first render on
    expect(ask).toHaveBeenCalledTimes(1)
    act(() => again.result.current.reload())
    await waitFor(() => expect(again.result.current.data).toBe(2))
  })

  it('are never kept for a failed request, or without a key', async () => {
    let fail = true
    const ask = vi.fn(async () => {
      if (fail) throw new Error('down')
      return 'up'
    })
    const a = renderHook(() => useAsync(ask, [], 'kept-2'))
    await waitFor(() => expect(a.result.current.error?.message).toBe('down'))
    a.unmount()
    fail = false
    const b = renderHook(() => useAsync(ask, [], 'kept-2'))
    await waitFor(() => expect(b.result.current.data).toBe('up'))

    const plain = vi.fn(async () => 1)
    const c = renderHook(() => useAsync(plain, []))
    await waitFor(() => expect(c.result.current.data).toBe(1))
    c.unmount()
    const d = renderHook(() => useAsync(plain, []))
    await waitFor(() => expect(d.result.current.data).toBe(1))
    expect(plain).toHaveBeenCalledTimes(2)
  })

  it('belong to their own question: a new one aborts the old and does not show its answer', async () => {
    const seen: AbortSignal[] = []
    const { result, rerender } = renderHook(
      ({ q }) =>
        useAsync(
          (s) => {
            seen.push(s)
            return new Promise<string>((ok) => setTimeout(() => ok(`answer ${q}`), q === 'slow' ? 60 : 5))
          },
          [q],
          `q-${q}`,
        ),
      { initialProps: { q: 'slow' } },
    )
    rerender({ q: 'quick' })
    expect(seen[0].aborted).toBe(true)
    await waitFor(() => expect(result.current.data).toBe('answer quick'))
    await new Promise((r) => setTimeout(r, 80))
    expect(result.current.data).toBe('answer quick')
  })
})
