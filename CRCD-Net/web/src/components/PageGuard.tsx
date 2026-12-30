import { CircleAlert } from 'lucide-react'
import { Component, type ReactNode } from 'react'
import { Spinner } from './ui'

/** A page's code could not be fetched: the server is off, or the app was built again while this tab was open. */
export class NoCode extends Error {}

/** A loader whose failure can be told from an error inside the page. */
export const fetched =
  <T,>(load: () => Promise<T>) =>
  () =>
    load().catch((e: unknown): never => {
      throw new NoCode(String(e))
    })

/** True when the server hands out another build than the one this tab runs: its page then names other files. */
export async function builtAgain(): Promise<boolean> {
  const own = document.querySelector('script[type="module"][src]')?.getAttribute('src')
  if (!own) return false
  try {
    const r = await fetch('./', { cache: 'no-store' })
    return r.ok && !(await r.text()).includes(own)
  } catch {
    return false
  }
}

interface Props {
  /** the address; another one gets another try */
  at: string
  children: ReactNode
  reload?: () => void
}
interface State {
  at: string
  error: Error | null
  asking: boolean
}

/** Keeps an error inside its page: the menu and the other pages stay. Where only the code of an older build is gone,
 *  the tab takes the new one by itself. It cannot go round in circles, because the reloaded tab runs the new build. */
export class PageGuard extends Component<Props, State> {
  state: State = { at: this.props.at, error: null, asking: false }

  static getDerivedStateFromError(e: unknown): Partial<State> {
    return { error: e instanceof Error ? e : new Error(String(e)), asking: e instanceof NoCode }
  }

  static getDerivedStateFromProps(p: Props, s: State): Partial<State> | null {
    return p.at === s.at ? null : { at: p.at, error: null, asking: false }
  }

  componentDidCatch(e: unknown) {
    if (e instanceof NoCode) void builtAgain().then((yes) => (yes ? this.reload() : this.setState({ asking: false })))
  }

  reload = () => (this.props.reload ?? (() => window.location.reload()))()

  render() {
    const { error, asking } = this.state
    if (!error) return this.props.children
    return (
      <div className="page">
        {asking ? (
          <Spinner label="Loading" />
        ) : (
          <div className="notice error" role="alert">
            <CircleAlert size={18} aria-hidden />
            <span className="grow">
              {error instanceof NoCode ? (
                <>
                  <b>This page did not load.</b> Check that the server is still running.
                </>
              ) : (
                <>
                  <b>This page stopped on an error.</b> The other pages still work. It says: {error.message}
                </>
              )}
            </span>
            <button type="button" className="btn small" onClick={this.reload}>
              Reload
            </button>
          </div>
        )}
      </div>
    )
  }
}
