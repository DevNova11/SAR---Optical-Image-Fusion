import { describe, expect, it } from 'vitest'
import { checkpointName, classifierDefaultNote, classifierName, fusionDefaultNote } from './checkpoints'

const winner = { path: 'w.pt', status: 'found', name: 'w', label: 'Final model, seed 0', group: "The study's model" }
const v2 = { path: 'v.pt', status: 'found', name: 'v', label: 'Longer training with radar dropout, seed 0', group: 'Trained after the study' }

it('says how the default classifier was picked, only where it is not the study’s', () => {
  expect(classifierDefaultNote({ default_source: 'section_t' })).toMatch(/picked on the validation sites/)
  expect(classifierDefaultNote({ default_source: 'discovered' })).toBeNull()
  expect(classifierDefaultNote(undefined)).toBeNull()
})

describe("the Explorer's note on which fill model is the default", () => {
  it('names the study model, the kept v2, or a machine override, and never calls v2 kept unless the API says so', () => {
    expect(fusionDefaultNote({ default: 'w.pt', options: [winner, v2], default_source: 'discovered' })).toBe("The default is the study's model.")
    expect(fusionDefaultNote({ default: 'v.pt', options: [winner, v2], default_source: 'program_m' })).toContain('kept by a check in unseen regions, and never scored on the test sites')
    const env = fusionDefaultNote({ default: 'v.pt', options: [winner, v2], default_source: 'env' })
    expect(env).toContain('set on this machine')
    expect(env).not.toContain('kept')
    expect(fusionDefaultNote({ default: null, options: [] })).toBe("The default is the study's model.")
  })
})

describe('which models a comparison used', () => {
  it('names the fill and classifier by their labels and flags a fill model that is not the study model', () => {
    const g = { options: [winner, v2] }
    expect(checkpointName(g, 'w.pt', 'fusion')).toBe('Final model, seed 0')
    expect(checkpointName(g, 'v.pt', 'fusion')).toBe("Longer training with radar dropout, seed 0 (not the study's model)")
    expect(checkpointName(g, 'fusion/weights/x/other.pt', 'fusion')).toBe("other.pt (not the study's model)")
    expect(checkpointName(undefined, null, 'classifier')).toBe('none')
    const c = { path: 'c.pt', status: 'found', name: 'c', label: 'Classifier, radar + optical, seed 0', group: "The study's classifier" }
    expect(checkpointName({ options: [c] }, 'c.pt', 'classifier')).toBe('radar + optical, seed 0')
  })
})

describe('a run by its plain name', () => {
  it("uses the study's name for it, with or without a seed, and says so when it has none", () => {
    const names = { c04_p2_temporal: 'with multi-date features' }
    expect(classifierName(names, 'c04_p2_temporal_s1')).toBe('with multi-date features, seed 1')
    expect(classifierName(names, 'c04_p2_temporal')).toBe('with multi-date features')
    expect(classifierName(names, 'c09_other')).toBeNull()
    expect(classifierName(undefined, 'c04_p2_temporal')).toBeNull()
  })
})
