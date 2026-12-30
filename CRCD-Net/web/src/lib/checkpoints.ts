import type { CkptOption } from './api'

const STUDY = "The study's model"
const LATER = 'Trained after the study'

/** Which fusion model the Explorer's default is, in plain words, from the API's checkpoint block: the study's model,
 *  program M's post-hoc v2 once the unseen-region check kept it, or a file set on this machine (CRCD_FUSION_CKPT). */
export function fusionDefaultNote(g: {
  default: string | null
  options: CkptOption[]
  default_source?: 'discovered' | 'program_m' | 'section_t' | 'env' | null
}): string {
  const def = g.options.find((o) => o.path === g.default)
  const name = def?.label ?? g.default ?? ''
  if (g.default_source === 'env')
    return def?.group === STUDY
      ? "The default is the study's model, set on this machine."
      : `The default is ${name}, set on this machine (CRCD_FUSION_CKPT); it is not the study's model.`
  if (g.default_source === 'program_m' && def?.group === LATER)
    return "The default was trained after the study: chosen on the validation sites, kept by a check in unseen regions, and never scored on the test sites. The Evaluation page scores the study's model."
  if (!def || def.group === STUDY) return "The default is the study's model."
  return `The default is ${name}; it is not the study's model.`
}

/** Which land-cover classifier a comparison starts with, and how it was picked. Null when it is the study's own. */
export function classifierDefaultNote(g: { default_source?: string | null } | undefined): string | null {
  return g?.default_source === 'section_t'
    ? 'The default classifier agrees best after the multi‑date fill. That was picked on the validation sites. The Evaluation page uses the study’s classifier unless it says otherwise.'
    : null
}

/** "Final model, seed 0" for a path the API offers, else the file name; a fusion model that is not the study's model
 *  says so, since the Evaluation page's scores describe only the study's model. */
export function checkpointName(g: { options: CkptOption[] } | undefined, path: string | null, kind: 'fusion' | 'classifier'): string {
  if (!path) return 'none'
  const o = g?.options.find((x) => x.path === path)
  const name = o?.label ?? path.split('/').pop() ?? path
  if (kind === 'fusion' && o?.group !== STUDY) return `${name} (not the study's model)`
  return kind === 'classifier' ? name.replace(/^Classifier, /, '') : name
}

/** A classifier run, or a family of runs without its seed ('c04_p2_temporal_s1', 'c04_p2_temporal'), in the study's
 *  plain words: "with multi-date features, seed 1". Null for a run the study has no name for. */
export function classifierName(names: Record<string, string> | undefined, id: string): string | null {
  const [, family, seed] = /^(.*?)(?:_s(\d+))?$/.exec(id)!
  const name = names?.[family]
  return name ? `${name}${seed ? `, seed ${seed}` : ''}` : null
}
