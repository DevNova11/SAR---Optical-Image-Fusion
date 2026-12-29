import { expect, it } from 'vitest'
import { overlayLabel } from './overlay'

it('the label names the picture and says when it is not the one on show', () => {
  expect(overlayLabel('Radar', 'ready')).toBe('Radar')
  expect(overlayLabel('Radar', 'loading')).toBe('Radar: loading')
  expect(overlayLabel('Radar', 'failed')).toBe('Radar: could not load')
})
