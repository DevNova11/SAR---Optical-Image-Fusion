import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'
import example from '../assets/home/example.json'
import type { Aoi, ChangeSource, Meta, ResultsPayload } from './api'

export interface AsyncState<T> {
  data: T | null
  error: Error | null
  loading: boolean
  reload: () => void
}

/** Answers kept for the life of the tab, by key, so a page that was open before shows them at once when it is opened
 *  again. Only for requests whose answer does not change on its own. reload() forgets the answer before it asks again: the
 *  visitor may go to another page before the new one is here, and that page must not start from the old one. */
const kept = new Map<string, unknown>()

/** Run an abortable request when deps change; the previous one is aborted. With `key`, the answer is kept and reused. */
export function useAsync<T>(fn: ((signal: AbortSignal) => Promise<T>) | null, deps: unknown[], key?: string): AsyncState<T> {
  const have = fn && key !== undefined && kept.has(key)
  const [state, setState] = useState<{ data: T | null; error: Error | null; loading: boolean }>(() => ({
    data: have ? (kept.get(key!) as T) : null,
    error: null,
    loading: !!fn && !have,
  }))
  const [tick, setTick] = useState(0)
  const lastTick = useRef(0)
  const now = useRef({ fn, key })
  now.current = { fn, key }
  useEffect(() => {
    const { fn: f, key: k } = now.current
    const again = tick !== lastTick.current // reload() was called: ask again even when an answer is kept
    lastTick.current = tick
    if (!f) {
      setState({ data: null, error: null, loading: false })
      return
    }
    if (k !== undefined && !again && kept.has(k)) {
      setState({ data: kept.get(k) as T, error: null, loading: false })
      return
    }
    const ac = new AbortController()
    setState((s) => ({ data: s.data, error: null, loading: true }))
    f(ac.signal).then(
      (data) => {
        if (ac.signal.aborted) return
        if (k !== undefined) kept.set(k, data)
        setState({ data, error: null, loading: false })
      },
      (error: Error) => !ac.signal.aborted && setState({ data: null, error, loading: false }),
    )
    return () => ac.abort()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick])
  const reload = useCallback(() => {
    if (now.current.key !== undefined) kept.delete(now.current.key)
    setTick((t) => t + 1)
  }, [])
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

/** The site a page opens on: the requested one if valid, else the one Home's first screen shows (a visitor lands on a
 *  place they have just seen), else the first validation site, else the first one. */
export function pickAoi(aois: Aoi[], wanted?: string): Aoi | undefined {
  return aois.find((a) => a.aoi === wanted) ?? aois.find((a) => a.aoi === example.aoi) ?? aois.find((a) => a.split === 'val') ?? aois[0]
}

/** Whose land-cover maps Change compares: Dynamic World's, unless the visitor asks for the classifier's or a date has no
 *  labels here. (A clone of the repository has the demo scenes without them; a pulled area may miss some.) */
export function changeSource(aoi: Aoi | undefined, dates: (string | undefined)[], wanted?: string): { labelled: boolean; source: ChangeSource } {
  const labelled = !!aoi && dates.every((d) => !!d && aoi.dw_dates.includes(d))
  return { labelled, source: wanted === 'classifier' || !labelled ? 'classifier' : 'dw' }
}

/** Default AOI for the Change page: the requested one if valid, else a site with a known change story (validation
 *  first), so the page does not open on a site where nothing changed; else the usual default. */
export function pickChangeAoi(aois: Aoi[], storyAois: string[], wanted?: string): Aoi | undefined {
  const asked = aois.find((a) => a.aoi === wanted)
  if (asked) return asked
  const withStory = aois.filter((a) => storyAois.includes(a.aoi))
  return withStory.find((a) => a.split === 'val') ?? withStory[0] ?? pickAoi(aois)
}
