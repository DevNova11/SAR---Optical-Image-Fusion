import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { Aoi } from '../lib/api'
import { SiteHeader, SiteSelect } from './SiteHeader'

afterEach(cleanup)

const site = (aoi: string, split: Aoi['split']): Aoi => ({ aoi, split, dates: ['2020-01-01', '2021-01-01'], dw_dates: [], bounds: null, center: null })
const AOIS = [site('mandya_city', 'train'), site('dubai_islands_v2', 'val')]

describe('SiteSelect', () => {
  it('lists validation sites first and ends with a disabled line for the withheld test sites', () => {
    const onChange = vi.fn()
    render(<SiteSelect aois={AOIS} value="dubai_islands_v2" withheld={7} onChange={onChange} />)
    const select = screen.getByRole('combobox', { name: 'Site' }) as HTMLSelectElement
    const options = Array.from(select.options)
    expect(options[0].value).toBe('dubai_islands_v2')
    const last = options[options.length - 1]
    expect(last.textContent).toBe('7 test sites not shown')
    expect(last.disabled).toBe(true)
    fireEvent.change(select, { target: { value: 'mandya_city' } })
    expect(onChange).toHaveBeenCalledWith('mandya_city')
  })

  it('adds no test-site line when nothing is withheld', () => {
    render(<SiteSelect aois={AOIS} value="mandya_city" onChange={() => {}} />)
    expect(screen.queryByText(/test sites not shown/)).toBeNull()
  })
})

describe('SiteHeader', () => {
  it('names the site as the page heading and renders the note before the controls', () => {
    render(
      <SiteHeader aoi={AOIS[1]} sub="Land-cover change between two dates" site={<span>picker</span>} note={<p>the caveat</p>}>
        <button type="button">Run</button>
      </SiteHeader>,
    )
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('Dubai Islands v2')
    const note = screen.getByText('the caveat')
    const run = screen.getByRole('button', { name: 'Run' })
    expect(note.compareDocumentPosition(run) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  })

  it('leaves out the note and control rows when there are none', () => {
    const { container } = render(<SiteHeader aoi={AOIS[0]} sub="x" site={<span>picker</span>} />)
    expect(container.querySelector('.site-head-note')).toBeNull()
    expect(container.querySelector('.site-head-controls')).toBeNull()
  })
})
