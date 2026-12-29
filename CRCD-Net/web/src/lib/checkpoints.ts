import type { CkptOption } from './api'

const STUDY = "The study's model"
const V2 = 'Post-hoc v2 candidate'

/** The study's final fill (the Stage A winner, first seed offered): the model the Evaluation page is about, whatever the
 *  Explorer's default is. Null when the API does not offer it. */
export function studyFill(g: { options: CkptOption[] } | undefined): string | null {
  return g?.options.find((o) => o.group === STUDY)?.path ?? null
}

/** True when the Explorer's default fill is not the study's model (program M's v2, or a file set on this machine). */
export function defaultIsNotStudy(g: { default: string | null; options: CkptOption[] } | undefined): boolean {
  if (!g?.default) return false
  return g.options.find((o) => o.path === g.default)?.group !== STUDY
}

/** Which fusion model the Explorer's default is, in plain words, from the API's checkpoint block: the study's model,
 *  program M's post-hoc v2 once the unseen-region check kept it, or a file set on this machine (CRCD_FUSION_CKPT). */
export function fusionDefaultNote(g: {
  default: string | null
  options: CkptOption[]
  default_source?: 'discovered' | 'program_m' | 'env' | null
}): string {
  const def = g.options.find((o) => o.path === g.default)
  const name = def?.label ?? g.default ?? ''
  if (g.default_source === 'env')
    return def?.group === STUDY
      ? "The default is the study's model, set on this machine."
      : `The default is ${name}, set on this machine (CRCD_FUSION_CKPT); it is not the study's model.`
  if (g.default_source === 'program_m' && def?.group === V2)
    return `The default is ${name}: chosen after the test run on validation and kept by the unseen-region check, never scored on the test sites (Evaluation, program M). Every score on the Evaluation page is the study's model.`
  if (!def || def.group === STUDY) return "The default is the study's model."
  return `The default is ${name}; it is not the study's model.`
}

/** A short name for the default fill model, for the Home page's facts row: the study's model by its label, program M's
 *  v2 as "v2, post hoc" (it has no test score), anything else by its label or file name. */
export function fusionShortName(g: { default: string | null; options: CkptOption[] } | undefined): string {
  if (!g?.default) return 'none'
  const o = g.options.find((x) => x.path === g.default)
  if (o?.group === V2) return 'v2, post hoc'
  return o?.label ?? g.default.split('/').pop()?.replace(/\.pt$/, '') ?? g.default
}

/** "Stage A winner, seed 0" for a path the API offers, else the file name; a fusion model that is not the study's model
 *  says so, since the Evaluation page's scores describe only the study's model. */
export function checkpointName(g: { options: CkptOption[] } | undefined, path: string | null, kind: 'fusion' | 'classifier'): string {
  if (!path) return 'none'
  const o = g?.options.find((x) => x.path === path)
  const name = o?.label ?? path.split('/').pop() ?? path
  if (kind === 'fusion' && o?.group !== STUDY) return `${name} (not the study's model)`
  return kind === 'classifier' ? name.replace(/^Classifier, /, '') : name
}
