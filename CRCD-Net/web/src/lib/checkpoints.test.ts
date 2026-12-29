import { describe, expect, it } from 'vitest'
import { checkpointName, defaultIsNotStudy, fusionDefaultNote, fusionShortName, studyFill } from './checkpoints'

const winner = { path: 'w.pt', status: 'found', name: 'w', label: 'Stage A winner, seed 0', group: "The study's model" }
const v2 = { path: 'v.pt', status: 'found', name: 'v', label: 'Longer training + radar dropout (program M v2), seed 0', group: 'Post-hoc v2 candidate' }

describe("the Explorer's note on which fill model is the default", () => {
  it('names the study model, the kept v2, or a machine override, and never calls v2 kept unless the API says so', () => {
    expect(fusionDefaultNote({ default: 'w.pt', options: [winner, v2], default_source: 'discovered' })).toBe("The default is the study's model.")
    expect(fusionDefaultNote({ default: 'v.pt', options: [winner, v2], default_source: 'program_m' })).toContain('kept by the unseen-region check, never scored on the test sites')
    const env = fusionDefaultNote({ default: 'v.pt', options: [winner, v2], default_source: 'env' })
    expect(env).toContain('set on this machine')
    expect(env).not.toContain('kept')
    expect(fusionDefaultNote({ default: null, options: [] })).toBe("The default is the study's model.")
  })
})

describe('which models a comparison used', () => {
  it('names the fill and classifier by their labels and flags a fill model that is not the study model', () => {
    const g = { options: [winner, v2] }
    expect(checkpointName(g, 'w.pt', 'fusion')).toBe('Stage A winner, seed 0')
    expect(checkpointName(g, 'v.pt', 'fusion')).toBe("Longer training + radar dropout (program M v2), seed 0 (not the study's model)")
    expect(checkpointName(g, 'fusion/weights/x/other.pt', 'fusion')).toBe("other.pt (not the study's model)")
    expect(checkpointName(undefined, null, 'classifier')).toBe('none')
    const c = { path: 'c.pt', status: 'found', name: 'c', label: 'Classifier, radar + optical, seed 0', group: "The study's classifier" }
    expect(checkpointName({ options: [c] }, 'c.pt', 'classifier')).toBe('radar + optical, seed 0')
  })
})

describe("the Home page's short name for the default fill model", () => {
  it('marks v2 as post hoc and keeps the study model by its label', () => {
    expect(fusionShortName({ default: 'v.pt', options: [winner, v2] })).toBe('v2, post hoc')
    expect(fusionShortName({ default: 'w.pt', options: [winner, v2] })).toBe('Stage A winner, seed 0')
    expect(fusionShortName({ default: 'fusion/weights/x/other.pt', options: [] })).toBe('other')
    expect(fusionShortName({ default: null, options: [] })).toBe('none')
    expect(fusionShortName(undefined)).toBe('none')
  })
})

describe("the study's final fill", () => {
  it('is the first model of the study group, whatever the default is', () => {
    expect(studyFill({ options: [v2, winner] })).toBe('w.pt')
    expect(studyFill({ options: [v2] })).toBeNull()
    expect(studyFill(undefined)).toBeNull()
    expect(defaultIsNotStudy({ default: 'v.pt', options: [winner, v2] })).toBe(true)
    expect(defaultIsNotStudy({ default: 'w.pt', options: [winner, v2] })).toBe(false)
    expect(defaultIsNotStudy({ default: null, options: [winner] })).toBe(false)
  })
})
