import { expect, it } from 'vitest'
import css from './paper.css?raw'

it('has coloured grounds printed, which browsers leave out by themselves: without them no key has its squares', () => {
  const root = /@media print \{\s*:root \{([^}]*)\}/.exec(css)?.[1] ?? ''
  expect(root).toMatch(/\n\s*print-color-adjust: exact;/)
  expect(root).toMatch(/\n\s*-webkit-print-color-adjust: exact;/)
})
