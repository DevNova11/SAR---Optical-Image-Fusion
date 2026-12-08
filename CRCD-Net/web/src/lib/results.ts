// Selectors over the normalised /api/web/results payload. Pure (unit-tested in results.test.ts).
import type { Benchmark, Contrast, FusionEval, Gain, ResultsPayload } from './api'
import { isNum } from './format'

export interface RunGain extends Gain {
  run: string
  file: string
}

/** PSNR (or another metric) gain of each evaluated fusion run over the Gaussian fill at one cloud level, largest
 *  first. Runs without that level or metric are skipped. */
export function fillGains(evals: FusionEval[], level = 'headline_25', metric = 'psnr'): RunGain[] {
  const out: RunGain[] = []
  for (const e of evals) {
    const g = e.levels[level]?.gain?.[metric]
    if (g && isNum(g.mean)) out.push({ ...g, run: e.run, file: e.file })
  }
  return out.sort((a, b) => (b.mean ?? 0) - (a.mean ?? 0))
}

export type Inputs = 'sar+optical' | 'optical only' | 'sar only'

/** Which inputs a fusion run used: from its config when recorded, else from the ablation name. */
export function runInputs(e: Pick<FusionEval, 'run' | 'config'>): Inputs {
  const c = e.config ?? {}
  const sar = typeof c.use_sar === 'boolean' ? c.use_sar : !/nosar/.test(e.run)
  const opt = typeof c.use_optical === 'boolean' ? c.use_optical : !/saronly/.test(e.run)
  return sar && opt ? 'sar+optical' : sar ? 'sar only' : 'optical only'
}

export function median(xs: number[]): number | null {
  const s = xs.filter(isNum).sort((a, b) => a - b)
  if (!s.length) return null
  const m = s.length >> 1
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2
}

/** Headline of the fill-quality evidence: median PSNR gain over the Gaussian fill for runs that use SAR + optical,
 *  next to the runs that drop SAR (the ablation that says whether SAR is what helps). */
export function fillHeadline(evals: FusionEval[], level = 'headline_25') {
  const byRun = new Map(evals.map((e) => [e.run, runInputs(e)]))
  const gains = fillGains(evals, level)
  const both = gains.filter((g) => byRun.get(g.run) === 'sar+optical')
  const noSar = gains.filter((g) => byRun.get(g.run) === 'optical only')
  const range = (gs: RunGain[]) => (gs.length ? [Math.min(...gs.map((g) => g.mean!)), Math.max(...gs.map((g) => g.mean!))] : null)
  return {
    n: both.length,
    median: median(both.map((g) => g.mean!)),
    range: range(both),
    ciAboveZero: both.filter((g) => g.ci95 && g.ci95[0] > 0).length,
    noSar: { n: noSar.length, range: range(noSar) },
  }
}

/** Levels present in any fusion eval, in the canonical order. */
export function levelsOf(res: Pick<ResultsPayload, 'fusion_eval' | 'landcover' | 'levels'>): string[] {
  const have = new Set<string>()
  for (const e of res.fusion_eval) Object.keys(e.levels).forEach((l) => have.add(l))
  for (const b of res.landcover) Object.keys(b.levels).forEach((l) => have.add(l))
  const canon = res.levels.filter((l) => have.has(l))
  return [...canon, ...[...have].filter((l) => !canon.includes(l)).sort()]
}

/** "Does a fill beat the no-fill classifier?" contrasts (nofill vs X) of the first land-cover benchmark. */
export function noFillContrasts(bench: Benchmark | undefined, level = 'headline_25'): Contrast[] {
  const L = bench?.levels[level]
  if (!L) return []
  return L.contrasts.filter((c) => c.name.startsWith('nofill vs') && c.name.includes('trained'))
}

/** A CI that contains 0 means "no detectable difference" at that level. */
export function ciVerdict(ci: [number, number] | null | undefined): 'better' | 'worse' | 'no difference' | 'unknown' {
  if (!ci || !isNum(ci[0]) || !isNum(ci[1])) return 'unknown'
  if (ci[0] > 0) return 'better'
  if (ci[1] < 0) return 'worse'
  return 'no difference'
}

/** Human name of a benchmark pipeline key: "fusion:e01_crcdnet_v2" -> "Fusion fill · e01_crcdnet_v2". */
export function pipelineLabel(p: string): string {
  if (p === 'nofill') return 'No fill · cloud-aware classifier'
  if (p === 'gaussian') return 'Gaussian fill'
  if (p === 'true') return 'True optical (upper bound)'
  if (p === 'mean') return 'Mean fill'
  if (p.startsWith('fusion:')) return `Fusion fill · ${p.slice(7)}`
  return p
}

export function classifierLabel(c: string): string {
  if (c === 'rule') return 'rule-based'
  return c.replace(/^trained:/, '')
}

/** Short name for a contrast: "nofill vs fusion:e01_crcdnet_v2 | trained:classifier_dw" -> "No fill − Fusion e01…". */
export function contrastLabel(name: string): string {
  const [pair] = name.split(/\s[|@]\s/)
  const [a, b] = pair.split(' vs ')
  const short = (p: string) =>
    p === 'nofill' ? 'No fill' : p === 'gaussian' ? 'Gaussian' : p.startsWith('fusion:') ? `Fusion ${p.slice(7)}` : p
  return b ? `${short(a.trim())} − ${short(b.trim())}` : name
}

const RUN_WORDS: Record<string, string> = {
  nosar: 'no SAR',
  saronly: 'SAR only',
  nomask: 'no mask input',
  nossim: 'no SSIM loss',
  plain: 'plain head',
  early: 'early fusion',
  mid: 'mid fusion',
  late: 'late fusion',
  xattn: 'cross-attention',
  shared: 'shared SAR branch',
  separate: 'separate SAR branch',
}

const LOSS_NAMES: Record<string, string> = {
  l1: 'L1',
  l1_ssim: 'L1+SSIM',
  l1_ssim_sam: 'L1+SSIM+SAM',
  l1_nomask: 'L1 no mask',
  l1_ssim_nomask: 'L1+SSIM no mask',
  l1_ssim_sam_nomask: 'L1+SSIM+SAM no mask',
}
const FUSION_SHORT: Record<string, string> = { early: 'early', mid: 'mid', late: 'late', xattn: 'x-attn' }
const SEARCH_RUN = /^(?:r\d|rl)_d(\d+)_w(\d+)_([a-z]+)(?:_(shared|separate))?(?:__([a-z0-9_]+?))?(__refine)?(?:_s(\d+))?$/

/** Stage A search runs (program/stage_a.py: <rung>_d<depth>_w<width>_<fusion>[_<branch>][__<loss>][__refine][_s<seed>])
 *  in a compact form, because the six round-2 runs differ only in loss, head and seed and a long name would be cut
 *  before the part that tells them apart: 'r2_d5_w64_early__l1_ssim__refine_s1' -> 'D5 W64 early, L1+SSIM, refine,
 *  seed 1' (D = depth, W = base width). Null when the id is not a search run. */
export function searchRunName(run: string): string | null {
  const m = SEARCH_RUN.exec(run)
  if (!m) return null
  const [, depth, width, fusion, branch, loss, refine, seed] = m
  const parts = [`D${depth} W${width} ${FUSION_SHORT[fusion] ?? fusion}${branch === 'shared' ? ' shared' : ''}`]
  if (loss) parts.push(LOSS_NAMES[loss] ?? loss)
  if (refine) parts.push('refine')
  if (seed !== undefined) parts.push(`seed ${seed}`)
  return parts.join(', ')
}

/** A run id as a person would say it: 'E_p2_unet_nosar_s0' -> 'UNet, no SAR, seed 0 (rescored)'; 'e02_unet_d4' ->
 *  'UNet, depth 4 (P1)'. The id itself stays on screen as the sublabel, so nothing is hidden by the translation. */
export function runName(run: string): string {
  const rescored = run.startsWith('E_')
  const body = rescored ? run.slice(2) : run
  const search = searchRunName(body)
  if (search) return `${search}${rescored ? ' (rescored)' : ''}`
  const tokens = body.split('_').filter(Boolean)
  let arch = ''
  let p1 = false
  let seed: string | null = null
  const parts: string[] = []
  for (const t of tokens) {
    let m: RegExpExecArray | null
    if (/^e\d\d$/.test(t)) p1 = true
    else if (/^(p\d|r\d|rl|full)$/.test(t)) continue
    else if (t === 'crcdnet') arch = 'CRCDNet'
    else if (t === 'unet') arch = 'UNet'
    else if ((m = /^d(\d+)$/.exec(t))) parts.push(`depth ${m[1]}`)
    else if ((m = /^w(\d+)$/.exec(t))) parts.push(`width ${m[1]}`)
    else if ((m = /^s(\d+)$/.exec(t))) seed = m[1]
    else if (/^v\d+$/.test(t)) arch = `${arch || 'model'} ${t}`
    else parts.push(RUN_WORDS[t] ?? t)
  }
  if (seed !== null) parts.push(`seed ${seed}`)
  const name = [arch || 'Run', ...parts].join(', ')
  return `${name}${p1 ? ' (P1)' : ''}${rescored ? ' (rescored)' : ''}`
}
