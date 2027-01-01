// Selectors over the normalised /api/web/results payload. Pure (unit-tested in lib.test.ts, redesign.test.ts and
// results.test.ts).
import type { Benchmark, Contrast, FusionEval, Gain, MCell, Multidate, ProgramM, ResultsPayload, RobustGroup, RobustRow, Robustness, SavedClaim } from './api'
import { fmtNum, fmtPct, isNum, levelLabel, uncapital } from './format'
import { homeDateFinding, homeLotRow, homeLotSentence, homeMapFinding, MULTIDATE, type HomeRow } from './multidate'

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

/** Levels present in any fusion eval, in the canonical order. */
export function levelsOf(res: Pick<ResultsPayload, 'fusion_eval' | 'landcover' | 'levels'>): string[] {
  const have = new Set<string>()
  for (const e of res.fusion_eval) Object.keys(e.levels).forEach((l) => have.add(l))
  for (const b of res.landcover) Object.keys(b.levels).forEach((l) => have.add(l))
  const canon = res.levels.filter((l) => have.has(l))
  return [...canon, ...[...have].filter((l) => !canon.includes(l)).sort()]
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

/** The land-cover benchmark to lead with: the one scored with the study's classifier (any training run of it), else the
 *  newest benchmark that is not a dev run, else the last one. */
export function primaryBenchmark(benches: Benchmark[], classifier?: string | null): Benchmark | undefined {
  return (
    (classifier ? benches.find((b) => b.classifiers.some((c) => !!c && runStem(c) === runStem(classifier))) : undefined) ??
    [...benches].reverse().find((b) => !/^dev/.test(b.name)) ??
    benches[benches.length - 1]
  )
}

/** The label of a benchmark kept behind the primary one. */
export function benchmarkSummary(b: Benchmark, primary?: Benchmark): string {
  const fills = b.fusion.filter((f): f is string => !!f)
  if (/^dev/.test(b.name) && fills.length && fills.every(isP1Run))
    return `early runs, with a classifier chosen on validation${primary ? '; replaced by the test above' : ''}`
  return `file ${b.name}`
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

/** Human name of a benchmark pipeline key: "fusion:p2_crcdnet" -> "Fill by CRCD‑Net". */
export function pipelineLabel(p: string): string {
  if (p === 'nofill') return 'No fill'
  if (p === 'gaussian') return 'Gaussian fill'
  if (p === 'true') return 'True image'
  if (p === 'mean') return 'Mean fill'
  if (p.startsWith('fusion:')) return `Fill by ${fillName(p.slice(7))}`
  return p
}

/** A benchmark fill's name inside a phrase: 'e01_crcdnet_v2' -> 'CRCD‑Net v2, P1'. */
export function fillName(id: string): string {
  return runName(id).replace(/ \(([^)]+)\)/g, ', $1')
}

export function classifierLabel(c: string): string {
  if (c === 'rule') return 'rule-based'
  return c.replace(/^trained:/, '')
}

/** Short name for a contrast: "nofill vs fusion:p2_crcdnet | trained:c01_p2_saropt" -> "No fill − Fill by CRCD‑Net". */
export function contrastLabel(name: string): string {
  const [pair] = name.split(/\s[|@]\s/)
  const [a, b] = pair.split(' vs ')
  return b ? `${pipelineLabel(a.trim())} − ${pipelineLabel(b.trim())}` : name
}

const RUN_WORDS: Record<string, string> = {
  nosar: 'no radar',
  saronly: 'radar only',
  nomask: 'no mask input',
  nossim: 'no SSIM loss',
  plain: 'plain head',
  early: 'early fusion',
  mid: 'mid fusion',
  late: 'late fusion',
  xattn: 'cross-attention',
  shared: 'shared radar branch',
  separate: 'separate radar branch',
}

const LOSS_NAMES: Record<string, string> = {
  l1: 'L1',
  l1_ssim: 'L1 + SSIM',
  l1_ssim_sam: 'L1 + SSIM + SAM',
  l1_nomask: 'L1, no mask',
  l1_ssim_nomask: 'L1 + SSIM, no mask',
  l1_ssim_sam_nomask: 'L1 + SSIM + SAM, no mask',
}
const SEARCH_RUN = /^(?:r\d|rl)_d(\d+)_w(\d+)_([a-z]+)(?:_(shared|separate))?(?:__([a-z0-9_]+?))?(__refine)?(?:_s(\d+))?$/

/** A saved loss key in words: 'l1_ssim_nomask' -> 'L1 + SSIM, no mask'. */
export function lossName(id: string): string {
  return LOSS_NAMES[id] ?? id
}

/** Stage A search runs (program/stage_a.py: <rung>_d<depth>_w<width>_<fusion>[_<branch>][__<loss>][__refine][_s<seed>])
 *  in words: 'r2_d5_w64_early__l1_ssim_s1' -> 'Depth 5, width 64, early fusion, L1 + SSIM, seed 1' (`loss` false leaves
 *  the loss out, for a table with a column for it). Null when the id is not a search run. */
export function searchRunName(run: string, withLoss = true): string | null {
  const m = SEARCH_RUN.exec(run)
  if (!m) return null
  const [, depth, width, fusion, branch, loss, refine, seed] = m
  const parts = [`Depth ${depth}`, `width ${width}`, RUN_WORDS[fusion] ?? fusion]
  if (branch === 'shared') parts.push(RUN_WORDS.shared)
  if (loss && withLoss) parts.push(lossName(loss))
  if (refine) parts.push('refine head')
  if (seed !== undefined) parts.push(`seed ${seed}`)
  return parts.join(', ')
}

/** A run id as a person would say it: 'E_p2_unet_nosar_s0' -> 'U‑Net, no radar, seed 0 (rescored)'; 'e02_unet_d4' ->
 *  'U‑Net, depth 4 (P1)'. The id itself stays on screen as the sublabel, so nothing is hidden by the translation. */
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
    else if (t === 'crcdnet') arch = 'CRCD‑Net'
    else if (t === 'unet') arch = 'U‑Net'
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

// ================================================================ the sentence over each chart of the Evaluation page
/** What the final fill's training runs say at one cloud level, by their site-level intervals: "At 25% cloud the study's
 *  fill beats the Gaussian fill by 0.67 to 0.72 dB, in all 3 training runs." Null when none was scored. */
export function fillAnswer(runs: RunGain[], level: string, unit: string, digits: number): string | null {
  const v = runs.map((r) => r.mean).filter(isNum)
  if (!v.length) return null
  const lo = Math.min(...v)
  const hi = Math.max(...v)
  const n = runs.length
  const of = (x: number, sign: boolean) => (sign ? signed(x, digits) : x.toFixed(digits))
  const span = (sign: boolean) => `${lo.toFixed(digits) === hi.toFixed(digits) ? of(lo, sign) : `${of(lo, sign)} to ${of(hi, sign)}`} ${unit}`
  const clear = runs.filter((r) => ciVerdict(r.aoi_ci95 ?? r.ci95) === 'better').length
  if (clear === n) return `At ${level} the study’s fill beats the Gaussian fill by ${span(false)}${n > 1 ? `, in all ${n} training runs` : ''}.`
  if (hi <= 0) return `At ${level} the study’s fill does not beat the Gaussian fill: ${span(true)}.`
  return `At ${level} the study’s fill gains ${span(true)} on the Gaussian fill, but ${
    n === 1 ? 'its interval reaches zero' : `the interval of ${n - clear} of ${n} training runs reaches zero`
  }.`
}

/** What a cloud level means: rectangles are drawn until it is passed, so the clouds hide more than it says. */
export function levelNote(evals: FusionEval[], level: string): string | null {
  const hidden = evals.map((e) => e.levels[level]?.hidden).find(isNum)
  return isNum(hidden) ? `The cloud cover is a minimum: at ${levelLabel(level).replace(' cloud', '')} the drawn clouds hide ${fmtPct(hidden)} of a scene on average.` : null
}

/** What the empty border of the exported scenes does to the gain at this cloud level, where it matters: every training
 *  run loses at least 0.1 dB (the study's smallest difference that counts) once the border is marked as missing data. */
export function borderNote(rb: Robustness | null | undefined, level: string): string | null {
  const rows = (rb?.frame?.[level] ?? []).filter((r) => isNum(r.as_scored.value) && isNum(r.no_data.value))
  if (!rows.length || !rows.every((r) => r.as_scored.value! - r.no_data.value! >= 0.1)) return null
  const v = rows.map((r) => r.no_data.value!)
  const lo = Math.min(...v).toFixed(2)
  const hi = Math.max(...v).toFixed(2)
  return `Part of this comes from the empty borders of the exported scenes: with the borders marked as missing data the gain is ${lo === hi ? lo : `${lo} to ${hi}`} dB.`
}

/** One interval per number: the study's PSNR gains at 25% cloud were saved twice, in the evaluation files and with the
 *  verdicts, and the two resamplings differ in the second decimal. The interval of the verdicts, the one docs/claims.md
 *  quotes, takes the place of the other wherever both files hold the same gain. */
export function withVerdictIntervals(evals: FusionEval[], rb: Robustness | null | undefined, finalFill: string | null | undefined): FusionEval[] {
  const f = ckptName(finalFill)
  const saved = (rb?.rows ?? []).filter((r) => r.group === 'val')
  if (!f || !saved.length) return evals
  return evals.map((e) => {
    const L = e.levels.headline_25
    const g = L?.gain.psnr
    if (!g || !isNum(g.mean) || runStem(e.run) !== runStem(f)) return e
    const r = saved.find((x) => e.run.endsWith(`_s${x.seed}`))
    if (!r?.ci || !isNum(r.ci[0]) || !isNum(r.ci[1]) || !isNum(r.value) || Math.abs(r.value - g.mean) > 5e-4) return e
    const psnr = { ...g, aoi_ci95: [r.ci[0], r.ci[1]] as [number, number] }
    return { ...e, levels: { ...e.levels, headline_25: { ...L, gain: { ...L.gain, psnr } } } }
  })
}

/** What radar is worth: the same network with and without it. */
export function radarAnswer(pair: { withSar: RunGain; noSar: RunGain } | null, unit: string, digits: number): string | null {
  if (!pair || !isNum(pair.withSar.mean) || !isNum(pair.noSar.mean)) return null
  const v = ciVerdict(pair.noSar.aoi_ci95 ?? pair.noSar.ci95)
  const tail = v === 'no difference' ? ', which is no clear gain' : ''
  return `A plain U‑Net gains ${signed(pair.withSar.mean, digits)} ${unit} with radar and ${signed(pair.noSar.mean, digits)} ${unit} without it${tail}.`
}

/** One training run of the final fill, scored by the land-cover map made after it (mIoU on the hidden pixels). */
export interface MapRun {
  run: string
  seed: number
  fill: number | null
  gaussian: number | null
  /** the gap left open: the classifier reads radar there */
  noFill: number | null
  gain: number | null
  ci95: [number, number] | null
}

export function mapRuns(evals: FusionEval[], level: string, isStudy: (run: string) => boolean): MapRun[] {
  return evals
    .filter((e) => isStudy(e.run) && e.levels[level])
    .map((e) => {
      const { downstream: d, downstream_gain: g } = e.levels[level]
      return {
        run: e.run,
        seed: Number(/_s(\d+)$/.exec(e.run)?.[1] ?? 0),
        fill: d.model ?? null,
        gaussian: d.gaussian_fill ?? null,
        noFill: d.cloud_masked_sar_fallback ?? null,
        gain: g?.mean ?? null,
        ci95: g?.ci95 ?? null,
      }
    })
    .filter((r) => isNum(r.fill))
    .sort((a, b) => a.seed - b.seed)
}

/** Does filling help the land-cover map? The intervals against the Gaussian fill, then the plain scores against no fill
 *  (no interval is saved for that pair, so the sentence only says which way it goes). */
export function landcoverClaim(runs: MapRun[]): string | null {
  const g = runs.map((r) => r.gain).filter(isNum)
  if (!g.length) return null
  const lo = Math.min(...g)
  const hi = Math.max(...g)
  const f = (x: number) => (lo > 0 ? x.toFixed(2) : signed(x, 2))
  const span = `${f(lo) === f(hi) ? f(lo) : `${f(lo)} to ${f(hi)}`} mIoU`
  const clear = runs.filter((r) => ciVerdict(r.ci95) === 'better').length
  const good = clear === runs.length
  const lead = good
    ? `The study’s fill gives a better land‑cover map than a Gaussian fill, by ${span}`
    : lo > 0
      ? `The study’s fill leads a Gaussian fill on the land‑cover map by ${span}, though not clearly in ${runs.length - clear === runs.length ? 'any' : 'every'} training run`
      : `The study’s fill does not clearly give a better land‑cover map than a Gaussian fill: ${span}`
  const pairs = runs.filter((r) => isNum(r.fill) && isNum(r.noFill))
  if (!pairs.length) return `${lead}.`
  const above = pairs.filter((r) => r.fill! > r.noFill!).length
  if (above === 0) return `${lead}, ${good ? 'but' : 'and'} no better than leaving the gap open.`
  if (above === pairs.length) return `${lead}, and a better one than leaving the gap open.`
  return `${lead}. Against leaving the gap open, the training runs disagree.`
}

/** The robustness chart in one sentence, by the saved verdicts. */
export function robustnessClaim(rb: Robustness | null | undefined): string | null {
  if (!rb) return null
  const by = (g: RobustGroup) => rb.rows.filter((r) => r.group === g)
  const sure = (rows: RobustRow[]) => rows.length > 0 && rows.every((r) => r.verdict === 'real' && (r.value ?? 0) > 0)
  const any = (rows: RobustRow[]) => rows.some((r) => r.verdict === 'real' && (r.value ?? 0) > 0)
  const out: string[] = []
  const real = by('real')
  if (real.length) out.push(sure(real) ? 'The gain holds under real clouds.' : 'Under real clouds the gain is not settled.')
  const loro = by('loro')
  const sar = by('sar_missing')
  const l = loro.length ? (sure(loro) ? 'it holds in regions the model never trained on' : any(loro) ? 'in regions the model never trained on it is not settled' : 'in regions the model never trained on it is not established') : null
  const m = sar.length ? (any(sar) ? 'some of it is left without radar' : 'without radar it is gone') : null
  const rest = [l, m].filter(Boolean).join(', and ')
  if (rest) out.push(`${rest[0].toUpperCase()}${rest.slice(1)}.`)
  return out.length ? out.join(' ') : null
}

/** How the architecture search narrowed down, from the decision files it saved. The first round is counted from its
 *  runs: its decision file says 62, because the summary of the 63rd was recovered later (30th of 63, so the choice
 *  stands; docs/experiments.md, Stage A rung 0). */
export function searchStory(deciders: Record<string, unknown> | null | undefined, runs: { name: string }[] = []): string | null {
  const d = (deciders ?? {}) as { promote1?: { n_rung0?: number; promoted?: string[] }; promote_loss?: { top_archs?: string[] }; promote2?: { runs?: string[] } }
  const first = runs.filter((r) => r.name.startsWith('r0_')).length || d.promote1?.n_rung0
  const second = d.promote1?.promoted?.length
  const third = d.promote_loss?.top_archs?.length
  const finals = d.promote2?.runs ? new Set(d.promote2.runs.map((r) => r.replace(/_s\d+$/, ''))).size : 0
  const parts = [
    first ? `${first} networks were tried briefly` : null,
    second ? `the best ${second} trained longer` : null,
    third ? `${third} of those were tried with other losses` : null,
    finals ? `and ${finals} finalists were trained in full with ${Math.round(d.promote2!.runs!.length / finals)} seeds each` : null,
  ].filter(Boolean)
  return parts.length ? `${parts.join(', ')}.` : null
}

/** Every saved classifier run against every story site: one row per run, one column per site. */
export function storyGrid(files: ResultsPayload['stories']) {
  const sites = [...new Map(files.flatMap((f) => f.stories).map((s) => [s.aoi, s])).values()]
  const rows = files.map((f) => ({ run: f.ckpt ?? f.name, file: f.file, cells: sites.map((x) => f.stories.find((s) => s.aoi === x.aoi) ?? null) }))
  return { sites, rows }
}

// ================================================================ how far the gain carries
export const ROBUST_ORDER: RobustGroup[] = ['val', 'real', 'loro', 'sar_missing']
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

const seedsOf = (rb: Robustness, g: RobustGroup) => rb.rows.filter((r) => r.group === g).sort((a, b) => a.seed - b.seed)

const HOME_CHECK: Record<RobustGroup, string> = {
  val: 'Fusion fill, drawn clouds',
  real: 'Fusion fill, real clouds',
  loro: 'Fusion fill, a region it never trained on',
  sar_missing: 'Fusion fill, radar switched off',
}

/** Home's chart: the four checks of the study's fill, first training seed with its interval, the range over seeds
 *  underneath, and the places drawn by lot before the harder two. From the saved rows only; a check without a value is left out. */
export function homeRows(rb: Robustness | null | undefined, md?: Multidate | null): HomeRow[] {
  if (!rb) return homeLotRow(md)
  return ROBUST_ORDER.flatMap((g) => {
    const lot = g === 'loro' ? homeLotRow(md) : []
    const rows = seedsOf(rb, g)
    const first = rows[0]
    if (!first || !isNum(first.value)) return lot
    const ci: [number, number] | null = first.ci && isNum(first.ci[0]) && isNum(first.ci[1]) ? [first.ci[0], first.ci[1]] : null
    const n = isNum(first.n_scenes) ? `${first.n_scenes} scenes` : ''
    return [...lot, { id: g, label: HOME_CHECK[g], sub: [n, rows.length > 1 ? spanText(rows) : null].filter(Boolean).join(', '), value: first.value, ci }]
  })
}

/* Claims of record that the API does not serve (it reads validation logs only, one classifier seed): fixed here, word
   for word from docs/claims.md. A6 / T4: the U-Net fill with and without radar, PSNR gain over the Gaussian fill, on
   validation and pooled over the withheld test sites. B4 / T6: no fill minus the fill of an earlier CRCD-Net (P2),
   hidden-pixel mIoU against Dynamic World, classifier c01 over 3 seeds. */
export const RADAR_CLAIM = { val: { with: 0.38, without: 0.08 }, test: { with: 0.48, without: 0.2 } }
export const NO_FILL_CLAIM: Record<'val' | 'test', { diff: number; ci95: [number, number] }> = {
  val: { diff: 0.02, ci95: [-0.052, 0.115] },
  test: { diff: -0.05, ci95: [-0.108, 0.033] },
}

/** What to read off Home's chart, plus the findings it does not hold. Every verdict follows the saved ones. With the
 *  multi-date fill scored, its gain over the fusion fill leads, and the chart says the rest about real clouds.
 *  `classifier`: the family that makes the app's land-cover maps. */
export function homeFindings(rb: Robustness | null | undefined, md?: Multidate | null, classifier = ''): { id: string; title: string; text: string }[] {
  const out: { id: string; title: string; text: string }[] = []
  const dates = homeDateFinding(md)
  if (dates) out.push(dates)
  if (rb) {
    const val = seedsOf(rb, 'val')
    const real = seedsOf(rb, 'real')
    const loro = seedsOf(rb, 'loro')
    const isReal = (rows: RobustRow[]) => rows.length > 0 && rows.every((r) => r.verdict === 'real')
    if (val.length && real.length && !dates) {
      const both = isReal(val) && isReal(real)
      out.push({
        id: 'holds',
        title: both ? 'The gain holds under real clouds' : 'Under real clouds the gain is not settled',
        text: both
          ? `All ${val.length} training runs beat the Gaussian fill, with drawn clouds and on ${real[0].n_scenes ?? 'the'} scenes with real ones.`
          : `Drawn clouds: ${spanText(val)} (${verdictText(val)}). Real clouds: ${spanText(real)} (${verdictText(real)}).`,
      })
    }
    if (loro.length) {
      const shown = isReal(loro)
      const lot = homeLotSentence(md)
      const region = `rained without a site’s region, the fusion fill gains ${spanText(loro)} there${
        shown ? '.' : `. ${loro.some((r) => r.verdict === 'real') ? 'Not every run shows' : 'No run shows'} that this is more than chance.`
      }`
      out.push({
        id: 'region',
        title: lot ? 'Both hold up at places nobody chose' : shown ? 'The network carries over to new regions' : 'The network is not established in new regions',
        text: lot ? `${lot} T${region}` : `T${region}${dates ? ' The multi‑date fill is fitted inside each scene, so no region is new to it.' : ''}`,
      })
    }
  }
  const { val: rv, test: rt } = RADAR_CLAIM
  const rows = md?.fill?.headline_25?.rows
  const at = (id: string) => rows?.find((r) => r.id === id)?.gain.value
  const [withSar, noSar] = [at(MULTIDATE), at('regression_nosar')]
  const real = md?.real_more?.claims.radar?.value
  const toDates = isNum(withSar) && isNum(noSar) ? ` To the multi‑date fill it adds ${fmtNum(withSar - noSar)} dB${isNum(real) ? ` under drawn clouds and ${fmtNum(real)} dB under real ones` : ''}.` : ''
  out.push({
    id: 'radar',
    title: 'Radar adds about 0.3 dB',
    text: `A plain U‑Net gains ${signed(rv.with)} dB with radar and ${signed(rv.without)} dB without it. On the withheld test sites it is ${signed(rt.with)} and ${signed(rt.without)}.${toDates || ' So radar is not all that helps.'}`,
  })
  const { val: nv, test: nt } = NO_FILL_CLAIM
  const map = homeMapFinding(md, classifier)
  out.push(
    map ?? {
      id: 'landcover',
      title: 'The land-cover map does not clearly improve',
      text: `A classifier that skips the fill agrees with Dynamic World’s labels about as well. Against an earlier network’s fill it is ${signed(nv.diff, 3)} mIoU [${signed(nv.ci95[0], 3)}, ${signed(nv.ci95[1], 3)}] on validation and ${signed(nt.diff, 3)} [${signed(nt.ci95[0], 3)}, ${signed(nt.ci95[1], 3)}] on the test sites.`,
    },
  )
  return out
}

/** What the chart of the harder checks cannot show: how real clouds are scored, what an unseen landscape type costs, and
 *  what the fill loses against itself without radar. The gains, intervals and verdicts are in the chart. */
export function robustnessReadings(rb: Robustness): { id: string; title: string; text: string }[] {
  const out: { id: string; title: string; text: string }[] = []
  if (rb.rows.some((r) => r.group === 'real'))
    out.push({
      id: 'real',
      title: 'Real clouds',
      text: 'Nobody knows what lay under a real cloud, so these fills are compared with the nearest clear date.',
    })
  const lolo = rb.lolo
  // a cost reads without its plus signs; one whose interval reaches below zero keeps them
  const cost = (t: string | null) => (t?.includes('−') ? t : (t?.replace(/\+/g, '') ?? null))
  const type = cost(claimText(lolo?.full_minus_lolo))
  const region = cost(claimText(lolo?.full_minus_loro))
  if (lolo && type && region) {
    const d = lolo.loro_minus_lolo
    const tail =
      !d || !isNum(d.value) || d.verdict === 'noise' || d.verdict === 'insufficient'
        ? 'The two cannot be told apart.'
        : `Between the two: ${claimText(d)}.`
    out.push({
      id: 'lolo',
      title: 'Unseen landscapes',
      text: `Leaving a landscape type out of training costs ${type}, leaving out the region ${region}. ${tail}`,
    })
  }
  const drop = claimText(rb.rows.find((r) => r.group === 'sar_missing' && r.drop)?.drop)
  if (drop) out.push({ id: 'sar_missing', title: 'Radar switched off', text: `Against its own score with radar, the fill moves by ${drop}.` })
  return out
}

// ================================================================ the later search (program M: a better way of training)
/** "+0.17 [+0.06, +0.31] real" for one training run's difference from the study's fill. */
export function mCellText(c: MCell | undefined, digits = 2): string {
  if (!c || !isNum(c.value)) return '—'
  const ci = c.ci && isNum(c.ci[0]) && isNum(c.ci[1]) ? ` [${signed(c.ci[0], digits)}, ${signed(c.ci[1], digits)}]` : ''
  return `${signed(c.value, digits)}${ci}${c.verdict ? ` ${c.verdict}` : ''}`
}

const COUNT = ['no', 'one', 'two', 'three', 'four', 'five', 'six']

/** Why the Explorer's fill is not the study's: what was tried, what the rule chose, and how it did in regions it never
 *  trained on. From the saved files only. */
export function laterFillStory(pm: ProgramM | null | undefined): string | null {
  if (!pm || !pm.candidates.length) return null
  const n = pm.candidates.length
  const tried = `After the study, ${COUNT[n] ?? n} other ${n === 1 ? 'way' : 'ways'} of training the same network ${n === 1 ? 'was' : 'were'} tried on the validation sites.`
  const w = pm.candidates.find((c) => c.winner)
  if (!w) return `${tried} None met the rule written down beforehand, so the study’s fill stays.`
  const head = `${tried} The rule written down beforehand chose one: ${uncapital(w.recipe)}.`
  const l = pm.loro
  if (!l || l.status === 'pending' || !l.seeds.length || !isNum(l.mean))
    return `${head} Its check in regions it never trained on is still running, and until then the study’s fill stays the default.`
  const inNew = `In regions it never trained on it scores ${signed(l.mean)} dB against the study’s way of training`
  if (l.status === 'interim') return `${head} ${inNew} in its first run. The second run decides, and until then the study’s fill stays the default.`
  return l.kept
    ? `${head} ${inNew} (mean of ${l.seeds.length} runs). A loss of up to ${l.mid.toFixed(2)} dB was allowed, so the Explorer now uses it. It was never scored on the test sites.`
    : `${head} ${inNew} (mean of ${l.seeds.length} runs), worse than the loss of ${l.mid.toFixed(2)} dB that was allowed, so the study’s fill stays the default.`
}

/** Why the rule turned a recipe down, in plain words; a reason it does not know is shown as saved. */
export function whyTurnedDown(reasons: string[]): string {
  const say = (r: string) => {
    const t = r.replace(/^s\d+:\s*/, '')
    if (/^val PSNR .* below the baseline$/.test(t)) return 'lower PSNR'
    if (/^composite SSIM .*, lower by/.test(t)) return 'lower composite SSIM'
    if (/^with current SAR missing the fill is/.test(t)) return 'worse than a Gaussian fill without radar'
    return t
  }
  return [...new Set(reasons.map(say))].join(' and ')
}

/** How evenly a gain in unseen regions is spread: in how many of them each run leads, and what is left without the one
 *  region that moves its mean most. Null when the files do not say. */
export function regionSpread(pm: ProgramM | null | undefined): string | null {
  const runs = [...(pm?.loro?.seeds ?? []), ...(pm?.loro?.later ?? [])].filter((r) => isNum(r.regions_ahead) && isNum(r.n_regions))
  if (!runs.length) return null
  const list = (v: string[]) => (v.length < 2 ? v.join('') : `${v.slice(0, -1).join(', ')} and ${v[v.length - 1]}`)
  const without = runs.map((r) => r.without_top?.value)
  const lead = `In the ${runs[0].n_regions} regions it never trained on, ${runs.length === 1 ? 'its run leads' : 'its runs lead'} in ${list(runs.map((r) => String(r.regions_ahead)))}`
  return without.every(isNum) ? `${lead}; without the one region that moves the mean most, ${list(without.map((x) => signed(x as number)))} dB is left.` : `${lead}.`
}

/** A run as the charts name it: the study's final fill by that name, every other run by runName without the
 *  "(rescored)" note (a rescore replaces the original, so the note tells no two runs apart; the ID keeps the E_). */
export function runLabel(run: string, finalFill?: string | null): string {
  const f = ckptName(finalFill)
  const seed = /_s(\d+)$/.exec(run)?.[1]
  if (f && runStem(run) === runStem(f)) return `The study’s fill${seed ? `, seed ${seed}` : ''}`
  return runName(baseRun(run))
}

/** One heading for a contrast table's p column when every row reports the same quantity, else "p" (each row then
 *  names its own): the one-sided share of bootstrap differences at or below zero, or a two-sided p. */
export function pColumn(cs: Pick<Contrast, 'p' | 'p_adj' | 'p_le_0'>[]): { head: string; mixed: boolean } {
  const two = cs.some((c) => c.p_adj !== null || c.p !== null)
  const one = cs.some((c) => c.p_adj === null && c.p === null && c.p_le_0 !== null)
  return one && !two ? { head: 'P(A − B ≤ 0)', mixed: false } : { head: 'p', mixed: one && two }
}
