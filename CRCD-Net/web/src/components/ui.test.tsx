import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, getJSON } from '../lib/api'
import { DotCIChart, niceTicks, tickDigits, twoLines } from './charts'
import { FadeImg } from './ImageTile'
import { ErrorNote, JumpNav, LinkList, Segmented, TableWrap } from './ui'

afterEach(cleanup)

describe('Segmented', () => {
  it('is a radio group that moves with the arrow keys', () => {
    const onChange = vi.fn()
    render(
      <Segmented
        label="Date"
        value="a"
        onChange={onChange}
        options={[
          { value: 'a', label: 'A' },
          { value: 'b', label: 'B' },
          { value: 'c', label: 'C', disabled: true },
        ]}
      />,
    )
    const group = screen.getByRole('radiogroup', { name: 'Date' })
    expect(screen.getByRole('radio', { name: 'A' }).getAttribute('aria-checked')).toBe('true')
    fireEvent.keyDown(group, { key: 'ArrowRight' })
    expect(onChange).toHaveBeenLastCalledWith('b')
    fireEvent.keyDown(group, { key: 'ArrowLeft' })
    expect(onChange).toHaveBeenLastCalledWith('b') // wraps over the disabled option
    fireEvent.click(screen.getByRole('radio', { name: 'B' }))
    expect(onChange).toHaveBeenCalledWith('b')
  })
})

describe('TableWrap', () => {
  let look = () => {}
  const size = (inside: number, window: number) => {
    vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockReturnValue(inside)
    vi.spyOn(HTMLElement.prototype, 'clientHeight', 'get').mockReturnValue(window)
  }
  beforeEach(() => {
    vi.stubGlobal(
      'ResizeObserver',
      class {
        constructor(f: () => void) {
          look = f
        }
        observe() {}
        disconnect() {}
      },
    )
  })
  afterEach(() => {
    vi.restoreAllMocks()
    vi.unstubAllGlobals()
  })
  const table = (
    <table>
      <caption>Every run</caption>
      <tbody>
        <tr>
          <td>1</td>
        </tr>
      </tbody>
    </table>
  )

  it('can be reached by the keyboard, under the name of its table, only while some of the table is out of sight', () => {
    render(<TableWrap tall>{table}</TableWrap>)
    size(900, 400)
    act(() => look())
    expect(screen.getByRole('region', { name: 'Every run' }).tabIndex).toBe(0)
    size(400, 400)
    act(() => look())
    expect(screen.queryByRole('region')).toBeNull()
  })

  it('takes a name of its own where it is given one', () => {
    render(<TableWrap label="All scores">{table}</TableWrap>)
    size(900, 400)
    act(() => look())
    expect(screen.getByRole('region', { name: 'All scores' })).toBeTruthy()
  })
})

describe('niceTicks', () => {
  it('gives clean, ascending ticks that cover the range', () => {
    const t = niceTicks(-0.2, 0.83, 5)
    expect(t[0]).toBeGreaterThanOrEqual(-0.2)
    expect(t[t.length - 1]).toBeLessThanOrEqual(0.83)
    expect(t).toContain(0)
    expect([...t].sort((a, b) => a - b)).toEqual(t)
  })
})

describe('tickDigits', () => {
  it('writes every tick exactly: a 0.25 step is never rounded to 0.3', () => {
    expect(tickDigits([-0.5, -0.25, 0, 0.25, 0.5])).toBe(2)
    expect(tickDigits([0, 0.5, 1])).toBe(1)
    expect(tickDigits([0, 1, 2])).toBe(0)
    expect(tickDigits([0.4, 0.45, 0.5])).toBe(2)
    expect(tickDigits([0, 0.1 + 0.2])).toBe(1)
  })
})

/** jsdom lays nothing out: give every element this width. */
const atWidth = (width: number, run: () => void) => {
  const spy = vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockReturnValue({ width, height: 300, left: 0, top: 0 } as DOMRect)
  try {
    run()
  } finally {
    spy.mockRestore()
  }
}

describe('DotCIChart', () => {
  it('prints each value and interval, and marks an off-scale row without repeating its value', () => {
    const chart = (
      <DotCIChart
        ariaLabel="gains"
        domain={[-0.2, 1]}
        unit="dB"
        valueHead="Gain, dB"
        rows={[
          { id: 'a', label: 'Run A', value: 0.67, ci: [0.41, 0.98], color: '#00f' },
          { id: 'b', label: 'Run B', value: -3.29, ci: null, color: '#888' },
        ]}
      />
    )
    const read = (width: number) => {
      let out: (string | null)[] = []
      atWidth(width, () => {
        const { container, unmount } = render(chart)
        out = [...container.querySelectorAll('text')].map((t) => t.textContent)
        unmount()
      })
      return out
    }
    for (const width of [900, 360]) {
      const texts = read(width)
      expect(texts).toContain('+0.67')
      expect(texts).toContain('[+0.41, +0.98]')
      expect(texts).toContain('−3.29')
      expect(texts).toContain('off scale')
      expect(texts.filter((t) => t?.includes('3.29'))).toHaveLength(1)
    }
    // the unit is said once: over the numbers where they have a heading, on the axis where they have none
    expect(read(900)).toContain('Gain, dB')
    expect(read(900).filter((t) => / dB$/.test(t ?? '') && t !== 'Gain, dB')).toEqual([])
    expect(read(360)).not.toContain('Gain, dB')
    expect(read(360).filter((t) => / dB$/.test(t ?? ''))).toEqual(['+1.00 dB'])
  })

  it('draws the training runs of one model as one block, named once', () => {
    const { container } = render(
      <DotCIChart
        ariaLabel="gains"
        unit="dB"
        valueHead="Gain, dB"
        markHead="Verdict"
        rows={[
          { id: 's0', label: 'Real clouds', sub: '24 scenes', value: 0.71, ci: [0.11, 1.4], color: '#00f', mark: 'real' },
          { id: 's1', label: '', value: 0.66, ci: [0.14, 1.27], color: '#00f', mark: 'real' },
          { id: 'x', label: 'Radar switched off', value: -0.15, ci: [-0.59, 0.21], color: '#00f', mark: 'noise' },
        ]}
      />,
    )
    const texts = [...container.querySelectorAll('text')].map((t) => t.textContent)
    expect(texts.filter((t) => t === 'Real clouds')).toHaveLength(1)
    expect(texts.filter((t) => t === 'real')).toHaveLength(2)
    expect(container.querySelectorAll('.rule')).toHaveLength(1) // one line, between the two blocks
    expect(container.querySelectorAll('circle')).toHaveLength(3)
  })
})

describe('a name in a chart', () => {
  const fits = (n: number) => (t: string) => t.length <= n
  const shorten = (n: number) => (t: string) => (t.length <= n ? t : `${t.slice(0, n - 1)}…`)
  const at = (text: string, n: number) => twoLines(text, fits(n), shorten(n))
  it('stays on one line when it fits, else breaks where the words part', () => {
    expect(at('Mean fill', 20)).toEqual(['Mean fill'])
    expect(at('Depth 5, width 64, early fusion, L1 + SSIM + SAM, seed 0', 40)).toEqual(['Depth 5, width 64, early fusion,', 'L1 + SSIM + SAM, seed 0'])
    expect(at('No fill − Fill by CRCD‑Net v2, P1', 26)).toEqual(['No fill', '− Fill by CRCD‑Net v2, P1'])
    expect(at('Fill by CRCD‑Net − Gaussian fill', 20)).toEqual(['Fill by CRCD‑Net', '− Gaussian fill'])
    expect(at('A region never trained on', 14)).toEqual(['A region never', 'trained on'])
  })
  it('is cut only when two lines are not enough', () => {
    expect(at('one two three four five six', 9)).toEqual(['one two', 'three fo…'])
    expect(at('unbreakable', 6)).toEqual(['unbre…'])
  })
  it('keeps the seed of a run readable in the chart of all runs', () => {
    const { container } = render(<DotCIChart ariaLabel="g" rows={[{ id: 'a', label: 'Depth 5, width 64, early fusion, L1 + SSIM + SAM, seed 2', value: 0.6, ci: [0.4, 0.8], color: '#888' }]} />)
    expect([...container.querySelectorAll('.name')].map((x) => x.textContent).join(' ')).toBe('Depth 5, width 64, early fusion, L1 + SSIM + SAM, seed 2')
  })
})

describe('ErrorNote', () => {
  it('says a request that got no answer in words, and lets a cancelled one pass as it is', async () => {
    const real = globalThis.fetch
    try {
      globalThis.fetch = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'))
      const e = await getJSON('/api/web/meta').then(() => null, (x: unknown) => x)
      expect(e).toBeInstanceOf(ApiError)
      expect((e as ApiError).message).toBe('No answer from the app’s server.')
      globalThis.fetch = vi.fn().mockRejectedValue(new DOMException('stop', 'AbortError'))
      await expect(getJSON('/api/web/meta')).rejects.toHaveProperty('name', 'AbortError')
    } finally {
      globalThis.fetch = real
    }
  })

  it('puts a plain sentence before an unexpected server error, and leaves a refusal as the server wrote it', () => {
    const again = vi.fn()
    const { rerender } = render(<ErrorNote error={new ApiError('RuntimeError: out of memory', 500)} onRetry={again} />)
    expect(screen.getByRole('alert').textContent).toContain('The server could not finish this. It says: RuntimeError: out of memory')
    fireEvent.click(screen.getByRole('button', { name: 'Try again' }))
    expect(again).toHaveBeenCalledTimes(1)
    rerender(<ErrorNote error={new ApiError('That site is a test site and is not shown.', 403)} />)
    expect(screen.getByRole('alert').textContent).toBe('That site is a test site and is not shown.')
  })

  it('offers another try only where it could help: not after a refusal, but after a server that was busy or silent', () => {
    const { rerender } = render(<ErrorNote error={new ApiError('Dynamic World labels are missing', 404)} onRetry={vi.fn()} />)
    expect(screen.queryByRole('button')).toBeNull()
    for (const status of [0, 409, 429, 500, 503]) {
      rerender(<ErrorNote error={new ApiError('later', status)} onRetry={vi.fn()} />)
      expect(screen.queryByRole('button', { name: 'Try again' })).not.toBeNull()
    }
  })
})

describe('LinkList', () => {
  it('keeps every comma with its link', () => {
    const go = vi.fn()
    const { container } = render(<LinkList items={['Mandya City', 'Thar Dunes'].map((label) => ({ key: label, label, onClick: () => go(label) }))} />)
    expect([...container.querySelectorAll('.nowrap')].map((x) => x.textContent)).toEqual(['Mandya City,', 'Thar Dunes'])
    fireEvent.click(screen.getByRole('button', { name: 'Thar Dunes' }))
    expect(go).toHaveBeenCalledWith('Thar Dunes')
  })
})

describe('JumpNav', () => {
  it('scrolls to the figure and moves focus there', () => {
    const scroll = vi.fn()
    render(
      <>
        <JumpNav items={[{ id: 'fig-x', label: 'Land cover' }]} />
        <h2 id="fig-x">Land cover after filling</h2>
      </>,
    )
    const target = document.getElementById('fig-x')!
    target.scrollIntoView = scroll
    fireEvent.click(screen.getByRole('button', { name: 'Land cover' }))
    expect(scroll).toHaveBeenCalledOnce()
    expect(document.activeElement).toBe(target)
  })
})

describe('FadeImg', () => {
  it('keeps the old picture on show until the new one is in, and starts a fresh image for it', () => {
    vi.useFakeTimers()
    try {
      const { container, rerender } = render(<FadeImg src="a.png" alt="1 Feb 2018" />)
      const first = screen.getByAltText('1 Feb 2018')
      fireEvent.load(first)
      act(() => vi.advanceTimersByTime(300))
      rerender(<FadeImg src="b.png" alt="1 Feb 2020" />)
      const second = screen.getByAltText('1 Feb 2020')
      expect(second).not.toBe(first)
      expect(second.className).not.toContain('loaded')
      expect(container.querySelector('.under')?.getAttribute('src')).toBe('a.png')
      fireEvent.load(second)
      expect(second.className).toContain('loaded')
      act(() => vi.advanceTimersByTime(300))
      expect(container.querySelector('.under')).toBeNull()
    } finally {
      vi.useRealTimers()
    }
  })

  it('never leaves the old picture under the name of one that failed', () => {
    const states: string[] = []
    const { container, rerender } = render(<FadeImg src="a.png" alt="a" onState={(s) => states.push(s)} />)
    fireEvent.load(screen.getByAltText('a'))
    rerender(<FadeImg src="gone.png" alt="gone" onState={(s) => states.push(s)} />)
    fireEvent.error(screen.getByAltText('gone'))
    expect(states[states.length - 1]).toBe('error')
    expect(container.querySelector('.under')).toBeNull()
  })
})
