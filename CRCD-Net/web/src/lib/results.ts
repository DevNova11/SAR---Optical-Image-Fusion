// Selectors over the normalised /api/web/results payload. Pure (unit-tested in lib.test.ts, redesign.test.ts and
// results.test.ts).
import type { Benchmark, Contrast, FusionEval, Gain, MCell, ProgramM, ResultsPayload, RobustGroup, RobustRow, Robustness, SavedClaim } from './api'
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

/** How a contrast table reads a row. A verdict saved with the benchmark (real / suggestive / noise, from the
 *  site-level test of evaluation/stats.py) is shown as is. Otherwise the reading comes from the per-scene interval,
 *  which is narrower than the site-level one the claims use, so it says which interval it read. */
export function contrastReading(c: Pick<Contrast, 'verdict' | 'ci95'>): string {
  if (c.verdict) return c.verdict
  const v = ciVerdict(c.ci95)
  if (v === 'better') return 'A higher (scene interval)'
  if (v === 'worse') return 'B higher (scene interval)'
  if (v === 'no difference') return 'interval includes 0'
  return '—'
}

/** A run id without the Stage E rescore prefix: 'E_p2_crcdnet_s0' -> 'p2_crcdnet_s0'. */
export function baseRun(run: string): string {
  return run.startsWith('E_') ? run.slice(2) : run
}

/** P1-protocol runs (e01 to e06): their saved downstream scores use classifier_dw, which was chosen on validation. */
export function isP1Run(run: string): boolean {
  return /^e\d\d_/.test(baseRun(run))
}

/** A checkpoint path or name as a run name: 'fusion/weights/stageA/r2_x_s0.pt' -> 'r2_x_s0'. */
export function ckptName(path: string | null | undefined): string | null {
  if (!path) return null
  return path.split(/[\\/]/).pop()!.replace(/\.pt$/, '') || null
}

/** A run without its seed: every seed of one configuration shares it. */
function runStem(run: string): string {
  return baseRun(run).replace(/_s\d+$/, '')
}

/** What an input ablation shares with its full-input twin: the id without the experiment number and the input
 *  token. 'E_p2_unet_nosar_s0' and 'E_p2_unet_full_s0' -> 'p2_unet_s0'; 'e03_unet_d4_nosar' and 'e02_unet_d4' ->
 *  'unet_d4'. */
function twinKey(run: string): string {
  return baseRun(run)
    .split('_')
    .filter((t) => t && !/^e\d\d$/.test(t) && t !== 'nosar' && t !== 'saronly' && t !== 'full')
    .join('_')
}

/** The runs Fig. 1 shows by default: every seed of the study's final fill, the fills scored in the land-cover
 *  benchmark, and each input ablation (no SAR, SAR only) next to its full-input twin. Empty when none match. */
export function keyRuns(evals: FusionEval[], opts: { fill?: string | null; benchFusion?: (string | null)[] }): Set<string> {
  const fill = ckptName(opts.fill)
  const fillStem = fill ? runStem(fill) : null
  const bench = new Set((opts.benchFusion ?? []).filter((f): f is string => !!f).map(baseRun))
  const out = new Set<string>()
  const ablationKeys = new Set<string>()
  for (const e of evals) {
    const inputs = runInputs(e)
    if (inputs !== 'sar+optical') {
      out.add(e.run)
      ablationKeys.add(twinKey(e.run))
    } else if ((fillStem && runStem(e.run) === fillStem) || bench.has(baseRun(e.run))) out.add(e.run)
  }
  for (const e of evals) if (runInputs(e) === 'sar+optical' && ablationKeys.has(twinKey(e.run))) out.add(e.run)
  return out
}

/** The gain of one checkpoint (the study's final fill), if it was evaluated. */
export function fillGainOf(gains: RunGain[], fill: string | null | undefined): RunGain | null {
  const name = ckptName(fill)
  return (name && gains.find((g) => baseRun(g.run) === name)) || null
}

/** The radar ablation at one level and metric: a run without SAR next to its full-input twin (Stage E rescores
 *  first, then P2, then P1). Null when no optical-only run has a twin with a value. */
export function radarAblation(gains: RunGain[], evals: FusionEval[]): { withSar: RunGain; noSar: RunGain } | null {
  const inputs = new Map(evals.map((e) => [e.run, runInputs(e)]))
  const rank = (r: string) => (r.startsWith('E_') ? 0 : isP1Run(r) ? 2 : 1)
  const noSar = gains.filter((g) => inputs.get(g.run) === 'optical only').sort((a, b) => rank(a.run) - rank(b.run))
  for (const n of noSar) {
    const twin = gains.find((g) => inputs.get(g.run) === 'sar+optical' && twinKey(g.run) === twinKey(n.run))
    if (twin) return { withSar: twin, noSar: n }
  }
  return null
}

/** The land-cover benchmark to lead with: the one scored with the classifier this app uses, else the newest
 *  benchmark that is not a dev run, else the last one. */
export function primaryBenchmark(benches: Benchmark[], classifier?: string | null): Benchmark | undefined {
  const clf = ckptName(classifier)
  return (
    (clf ? benches.find((b) => b.classifiers.includes(clf)) : undefined) ??
    [...benches].reverse().find((b) => !/^dev/.test(b.name)) ??
    benches[benches.length - 1]
  )
}

/** The label of a benchmark kept behind the primary one. */
export function benchmarkSummary(b: Benchmark, primary?: Benchmark): string {
  const fills = b.fusion.filter((f): f is string => !!f)
  if (/^dev/.test(b.name) && fills.length && fills.every(isP1Run))
    return `Dev run (${b.name}): P1 checkpoints and a classifier chosen on validation${primary ? `; superseded by ${primary.name}` : ''}`
  return `Land‑cover benchmark ${b.name}`
}

/** The two land-cover contrasts that answer "does the fill help the map?" for the first fusion fill of a benchmark,
 *  with the trained classifier: fusion fill vs Gaussian fill, and no fill (cloud-aware classifier) vs fusion fill. */
export function landcoverAnswer(bench: Benchmark | undefined, level: string) {
  const L = bench?.levels[level]
  const fusion = L?.rows.find((r) => r.pipeline.startsWith('fusion:'))?.pipeline
  if (!L || !fusion) return null
  const find = (a: string, b: string) =>
    L.contrasts.find((c) => {
      const [pair, clf = ''] = c.name.split(/\s[|@]\s/)
      return pair.trim() === `${a} vs ${b}` && clf.startsWith('trained')
    }) ?? null
  return { fusion: fusion.slice(7), vsGaussian: find(fusion, 'gaussian'), noFill: find('nofill', fusion) }
}

/** Human name of a benchmark pipeline key: "fusion:p2_crcdnet" -> "Fusion fill (CRCDNet)". */
export function pipelineLabel(p: string): string {
  if (p === 'nofill') return 'No fill · cloud-aware classifier'
  if (p === 'gaussian') return 'Gaussian fill'
  if (p === 'true') return 'True optical (upper bound)'
  if (p === 'mean') return 'Mean fill'
  if (p.startsWith('fusion:')) return `Fusion fill (${fillName(p.slice(7))})`
  return p
}

/** A benchmark fill's name inside brackets: 'e01_crcdnet_v2' -> 'CRCDNet v2, P1'. */
export function fillName(id: string): string {
  return runName(id).replace(/ \(([^)]+)\)/g, ', $1')
}

export function classifierLabel(c: string): string {
  if (c === 'rule') return 'rule-based'
  return c.replace(/^trained:/, '')
}

/** Short name for a contrast: "nofill vs fusion:p2_crcdnet | trained:c01_p2_saropt" -> "No fill − Fusion (CRCDNet)". */
export function contrastLabel(name: string): string {
  const [pair] = name.split(/\s[|@]\s/)
  const [a, b] = pair.split(' vs ')
  const short = (p: string) =>
    p === 'nofill' ? 'No fill' : p === 'gaussian' ? 'Gaussian' : p.startsWith('fusion:') ? `Fusion (${fillName(p.slice(7))})` : p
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

// ================================================================ how far the gain carries (Fig. 3)
export const ROBUST_ORDER: RobustGroup[] = ['val', 'real', 'loro', 'sar_missing']
export const ROBUST_SHORT: Record<RobustGroup, string> = {
  val: 'Validation, synthetic',
  real: 'Real clouds',
  loro: 'Unseen region (LORO)',
  sar_missing: 'Radar missing',
}

const signed = (x: number, d = 2) => `${x > 0 ? '+' : x < 0 ? '−' : ''}${Math.abs(x).toFixed(d)}`

/** "+0.66 to +0.72 dB" over the rows (one value: "+0.71 dB"). */
export function spanText(rows: { value: number | null }[], d = 2): string | null {
  const v = rows.map((r) => r.value).filter(isNum)
  if (!v.length) return null
  const lo = Math.min(...v)
  const hi = Math.max(...v)
  return lo.toFixed(d) === hi.toFixed(d) ? `${signed(lo, d)} dB` : `${signed(lo, d)} to ${signed(hi, d)} dB`
}

/** "real for all 3 seeds", or "suggestive / noise / suggestive (seeds 0 / 1 / 2)". */
export function verdictText(rows: RobustRow[]): string | null {
  const v = rows.map((r) => r.verdict)
  if (!v.length || v.some((x) => !x)) return null
  if (v.every((x) => x === v[0]))
    return `${v[0]} for ${v.length === 1 ? `seed ${rows[0].seed}` : v.length === 2 ? 'both seeds' : `all ${v.length} seeds`}`
  return `${v.join(' / ')} for seeds ${rows.map((r) => r.seed).join(' / ')}`
}

export function claimText(c: SavedClaim | null | undefined, d = 2): string | null {
  if (!c || !isNum(c.value)) return null
  const ci = c.ci && isNum(c.ci[0]) && isNum(c.ci[1]) ? ` [${signed(c.ci[0], d)}, ${signed(c.ci[1], d)}]` : ''
  return `${signed(c.value, d)} dB${ci}${c.verdict ? ` (${c.verdict})` : ''}`
}

/** Home's one line on how far the gain carries (real clouds, then unseen regions), from the saved rows only. */
export function carriesSummary(rb: Robustness | null | undefined): string | null {
  if (!rb) return null
  const by = (g: RobustGroup) => rb.rows.filter((r) => r.group === g).sort((a, b) => a.seed - b.seed)
  const real = by('real')
  const loro = by('loro')
  const parts: string[] = []
  if (real.length && spanText(real)) {
    const holds = real.every((r) => r.verdict === 'real')
    parts.push(
      `On ${real[0].n_scenes ?? 'the'} real cloudy scenes, checked against a clear date nearby, the gain ${holds ? 'holds' : 'is'}: ${spanText(real)} (${verdictText(real) ?? 'no verdict saved'}).`,
    )
  }
  if (loro.length && spanText(loro)) {
    const established = loro.some((r) => r.verdict === 'real')
    parts.push(
      `In a region the model never trained on it is ${spanText(loro)} (${verdictText(loro) ?? 'no verdict saved'})${established ? '' : ', smaller and not established'}.`,
    )
  }
  return parts.length ? parts.join(' ') : null
}

/** One plain sentence per check, written from the saved numbers only (null when a check has no data). */
export function robustnessReadings(rb: Robustness): { id: string; title: string; text: string }[] {
  const by = (g: RobustGroup) => rb.rows.filter((r) => r.group === g).sort((a, b) => a.seed - b.seed)
  const out: { id: string; title: string; text: string }[] = []
  const val = by('val')
  const real = by('real')
  if (real.length) {
    const vs = spanText(val)
    out.push({
      id: 'real',
      title: 'Real clouds',
      text: `On ${real[0].n_scenes ?? 'the'} real cloudy scenes, scored against the nearest clear date, the gain is ${spanText(real)} (${verdictText(real) ?? 'no verdict saved'})${vs ? `; on the synthetic validation clouds it is ${vs}` : ''}.`,
    })
  }
  const loro = by('loro')
  if (loro.length) {
    const established = loro.some((r) => r.verdict === 'real')
    const lv = loro.map((r) => r.value).filter(isNum)
    const vv = val.map((r) => r.value).filter(isNum)
    const smaller = lv.length > 0 && vv.length > 0 && Math.max(...lv) < Math.min(...vv)
    const tail = [smaller ? 'smaller than on validation' : null, established ? null : 'not established for any seed'].filter(Boolean).join(', and ')
    out.push({
      id: 'loro',
      title: 'A region it never trained on',
      text: `Models trained without the site's region gain ${spanText(loro)} on ${loro[0].n_scenes ?? 'the'} held-out scenes (${verdictText(loro) ?? 'no verdict saved'})${tail ? `: ${tail}` : ''}.`,
    })
  }
  const lolo = rb.lolo
  if (lolo?.loro_minus_lolo) {
    const sc = lolo.seed_counts
    const seeds = sc ? ` Seeds: full ${sc.full ?? '?'}, LORO ${sc.loro ?? '?'}, LOLO ${sc.lolo ?? '?'}.` : ''
    const d = lolo.loro_minus_lolo
    const lead =
      d.verdict === 'noise' || d.verdict === 'insufficient' || !isNum(d.value)
        ? 'Leaving out the landscape type cannot be told apart from leaving out the region'
        : d.value > 0
          ? 'Leaving out the landscape type costs more than leaving out the region'
          : 'Leaving out the landscape type costs less than leaving out the region'
    out.push({
      id: 'lolo',
      title: 'A landscape type it never trained on',
      text: `${lead}: LORO − LOLO ${claimText(d) ?? 'not saved'}. Against the full model, losing the type costs ${claimText(lolo.full_minus_lolo) ?? 'not saved'} and losing the region ${claimText(lolo.full_minus_loro) ?? 'not saved'}.${seeds}`,
    })
  }
  const sar = by('sar_missing').filter((r) => isNum(r.value))
  if (sar.length) {
    const dropRow = sar.find((r) => r.drop)
    const drop = claimText(dropRow?.drop)
    const v = sar.map((r) => r.value as number)
    const withCi = sar.every((r) => r.ci)
    const where =
      sar.length === 1
        ? `${v[0] < 0 ? `${Math.abs(v[0]).toFixed(2)} dB below` : `${v[0].toFixed(2)} dB above`} the Gaussian fill`
        : `${spanText(sar)} against the Gaussian fill`
    const how = withCi ? (verdictText(sar) ?? 'no verdict saved') : `seed ${sar[0].seed}, a point value with no interval`
    // with intervals: the radar is needed unless some seed keeps a real gain without it; without: by the sign
    const needs = withCi ? !sar.some((r) => r.verdict === 'real' && (r.value as number) > 0) : v.every((x) => x <= 0)
    out.push({
      id: 'sar_missing',
      title: 'Radar missing',
      text: `With the current radar image zeroed, the fill ${drop ? `moves ${drop} against itself with radar${sar.length > 1 ? ` (seed ${dropRow!.seed})` : ''} and ` : ''}ends ${where} (${how}).${needs ? ' The gain needs the radar.' : ''}`,
    })
  }
  return out
}

// ================================================================ program M (post-hoc search for a better fill)
/** "+0.17 [+0.06, +0.31] real" for one seed's candidate − Stage A cell. */
export function mCellText(c: MCell | undefined, digits = 2): string {
  if (!c || !isNum(c.value)) return '—'
  const ci = c.ci && isNum(c.ci[0]) && isNum(c.ci[1]) ? ` [${signed(c.ci[0], digits)}, ${signed(c.ci[1], digits)}]` : ''
  return `${signed(c.value, digits)}${ci}${c.verdict ? ` ${c.verdict}` : ''}`
}

/** One LORO seed: its pooled difference, and where the file has them, how many held-out regions it leads and the
 *  pooled difference without the region that moves it most (descriptive). */
export function loroSeedText(x: NonNullable<ProgramM['loro']>['seeds'][number]): string {
  const base = `seed ${x.seed}${x.after ? '*' : ''} ${mCellText(x)} dB`
  const parts: string[] = []
  if (isNum(x.regions_ahead) && isNum(x.n_regions)) parts.push(`ahead in ${x.regions_ahead} of ${x.n_regions} held‑out regions`)
  if (x.without_top && isNum(x.without_top.value)) parts.push(`${signed(x.without_top.value, 2)} without ${x.without_top.region.replace(/_/g, ' ')}`)
  return parts.length ? `${base} (${parts.join('; ')})` : base
}

/** The plain lead line: which recipe the rule chose, and where its LORO check stands, from the saved files only. */
export function programMLead(pm: ProgramM | null | undefined): string | null {
  if (!pm || !pm.candidates.length) return null
  const w = pm.candidates.find((c) => c.winner)
  if (!w) return 'No candidate met the rule fixed on 20 December; the Stage A model stays.'
  const head = `The rule fixed on 20 December chose ${w.recipe} (${w.id}) as the v2 candidate.`
  const l = pm.loro
  if (!l || l.status === 'pending' || !l.seeds.length)
    return `${head} Its check on regions it never trained on (LORO) is still running; until it is decided, the Stage A model stays the default.`
  const per = l.seeds.map((x) => `seed ${x.seed} ${mCellText(x)}`).join(', ')
  if (l.status === 'interim')
    return `${head} First LORO reading, candidate − Stage A recipe: ${per} dB. The decision waits for the second LORO seed; the Stage A model stays the default.`
  const mean = isNum(l.mean) ? `${signed(l.mean)} dB` : '—'
  return l.kept
    ? `${head} LORO, candidate − Stage A recipe: ${per} dB, mean ${mean}, within the ${l.mid.toFixed(2)} dB tolerance, so it meets the keep rule and is the web app's default fill (post hoc, never scored on test; every test score here is the Stage A model's).`
    : `${head} LORO, candidate − Stage A recipe: ${per} dB, mean ${mean}, below −${l.mid.toFixed(2)} dB: not kept; the Stage A model stays the default.`
}

/** A run as the charts name it: the study's final fill by that name, every other run by runName without the
 *  "(rescored)" note (a rescore replaces the original, so the note tells no two runs apart; the ID keeps the E_). */
export function runLabel(run: string, finalFill?: string | null): string {
  const f = ckptName(finalFill)
  const seed = /_s(\d+)$/.exec(run)?.[1]
  if (f && runStem(run) === runStem(f)) return `Final fill${seed ? `, seed ${seed}` : ''}`
  return runName(baseRun(run))
}

/** How many seeds of the final fill are among these runs. */
export function finalFillSeeds(runs: string[], finalFill?: string | null): number {
  const f = ckptName(finalFill)
  return f ? runs.filter((r) => runStem(r) === runStem(f)).length : 0
}

/** One heading for a contrast table's p column when every row reports the same quantity, else "p" (each row then
 *  names its own): the one-sided share of bootstrap differences at or below zero, or a two-sided p. */
export function pColumn(cs: Pick<Contrast, 'p' | 'p_adj' | 'p_le_0'>[]): { head: string; mixed: boolean } {
  const two = cs.some((c) => c.p_adj !== null || c.p !== null)
  const one = cs.some((c) => c.p_adj === null && c.p === null && c.p_le_0 !== null)
  return one && !two ? { head: 'P(A − B ≤ 0)', mixed: false } : { head: 'p', mixed: one && two }
}
