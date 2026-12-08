import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'
import type { Aoi, Meta, ResultsPayload } from './api'

export interface AsyncState<T> {
  data: T | null
  error: Error | null
  loading: boolean
  reload: () => void
}

/** Run an abortable request when deps change; the previous one is aborted. */
export function useAsync<T>(fn: ((signal: AbortSignal) => Promise<T>) | null, deps: unknown[]): AsyncState<T> {
  const [state, setState] = useState<{ data: T | null; error: Error | null; loading: boolean }>({
    data: null,
    error: null,
    loading: !!fn,
  })
  const [tick, setTick] = useState(0)
  const fnRef = useRef(fn)
  fnRef.current = fn
  useEffect(() => {
    const f = fnRef.current
    if (!f) {
      setState({ data: null, error: null, loading: false })
      return
    }
    const ac = new AbortController()
    setState((s) => ({ data: s.data, error: null, loading: true }))
    f(ac.signal).then(
      (data) => !ac.signal.aborted && setState({ data, error: null, loading: false }),
      (error: Error) => !ac.signal.aborted && setState({ data: null, error, loading: false }),
    )
    return () => ac.abort()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick])
  const reload = useCallback(() => setTick((t) => t + 1), [])
  return { ...state, reload }
}

export interface AppData {
  meta: AsyncState<Meta>
  aois: AsyncState<{ aois: Aoi[] }>
  results: AsyncState<ResultsPayload>
}

export const DataContext = createContext<AppData | null>(null)

export function useData(): AppData {
  const d = useContext(DataContext)
  if (!d) throw new Error('DataContext missing')
  return d
}

/** Default AOI for a page: the requested one if valid, else the first validation AOI, else the first one. */
export function pickAoi(aois: Aoi[], wanted?: string): Aoi | undefined {
  return aois.find((a) => a.aoi === wanted) ?? aois.find((a) => a.split === 'val') ?? aois[0]
}

/** Default AOI for the Change page: the requested one if valid, else a site with a known change story (validation
 *  first), so the page does not open on a site where nothing changed; else the usual default. */
export function pickChangeAoi(aois: Aoi[], storyAois: string[], wanted?: string): Aoi | undefined {
  const asked = aois.find((a) => a.aoi === wanted)
  if (asked) return asked
  const withStory = aois.filter((a) => storyAois.includes(a.aoi))
  return withStory.find((a) => a.split === 'val') ?? withStory[0] ?? pickAoi(aois)
}
