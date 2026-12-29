// The change stories: sites where a known change should show up, and what each saved classifier run made of them.
import type { ResultsPayload, Story } from './api'

export interface SiteStory extends Story {
  file: string
  /** all saved classifier runs checked on this site, and how many of them get the direction right */
  runs: number
  right: number
}

/** The story of one site as the page's own classifier (`ckpt`) read it, with the count over all saved runs beside it,
 *  so that one lucky or unlucky run is not the whole answer. Null when the site has no story. */
export function storyOf(files: ResultsPayload['stories'], aoi: string | undefined, ckpt?: string | null): SiteStory | null {
  const all = files.flatMap((f) => f.stories.filter((s) => s.aoi === aoi).map((s) => ({ ...s, file: f.file, run: f.ckpt ?? f.name })))
  if (!all.length) return null
  const stem = ckpt?.split('/').pop()?.replace(/\.pt$/, '')
  const { run: _run, ...own } = all.find((s) => s.run === stem) ?? all[0]
  return { ...own, runs: all.length, right: all.filter((s) => s.pass).length }
}
