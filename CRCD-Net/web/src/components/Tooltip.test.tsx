import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'
import { TooltipHost, useTooltip } from './Tooltip'

afterEach(cleanup)

function Mark() {
  const tip = useTooltip()
  return (
    <button type="button" {...tip.bind('+0.35 dB')}>
      a dot
    </button>
  )
}
const Page = ({ chart }: { chart: boolean }) => (
  <>
    {chart ? <Mark /> : <p>another page</p>}
    <TooltipHost />
  </>
)

describe('the tooltip', () => {
  it('opens on a mark and closes when the pointer leaves it', () => {
    render(<Page chart />)
    fireEvent.pointerEnter(screen.getByRole('button'))
    expect(screen.getByRole('tooltip').textContent).toBe('+0.35 dB')
    fireEvent.pointerLeave(screen.getByRole('button'))
    expect(screen.queryByRole('tooltip')).toBeNull()
  })

  it('does not outlive its mark, as on the way back to another page', async () => {
    const { rerender } = render(<Page chart />)
    fireEvent.pointerEnter(screen.getByRole('button'))
    expect(screen.getByRole('tooltip')).toBeTruthy()
    await act(async () => rerender(<Page chart={false} />))
    await waitFor(() => expect(screen.queryByRole('tooltip')).toBeNull())
  })
})
