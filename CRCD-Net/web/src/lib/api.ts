// Typed client for the Flask web API (backend/api/web_routes.py). Same origin: /api is proxied by Vite in dev and
// served by Flask next to the built app in production.

export type Split = 'train' | 'val' | 'unassigned' | 'live'
export type MethodId = 'baseline' | 'fusion' | 'cloud_aware'
export type LayerId = 's2_rgb' | 's2_nir' | 's1_false' | 'dw_labels'
export type Bounds = [number, number, number, number] // south, west, north, east

export interface Aoi {
  aoi: string
  split: Split
  dates: string[]
  dw_dates: string[]
  bounds: Bounds | null
  center: [number, number] | null
}

export interface Counts {
  train: number
  val: number
  test_withheld: number
  /** live areas pulled from Earth Engine on request (outside the study) */
  live?: number
  /** the study's scenes (live areas not counted) */
  scenes: number
}

/** Limits for a live pull (backend/web/live.py). */
export interface LiveLimits {
  min_side_km: number
  max_side_km: number
  max_area_km2: number
  earliest: string
  latest: string
  min_gap_days: number
  n_dates: { min: number; max: number; default: number }
  disclaimer: string
  /** Real-cloud search of a pulled area (added 2026-12-21): window length in days, pairs per search. */
  real?: { min_days: number; max_days: number; pairs: { min: number; max: number; default: number } }
}

/** [west, south, east, north] in degrees */
export type BBox = [number, number, number, number]

export interface LiveRequest {
  bbox: BBox
  start: string
  end: string
  n_dates: number
}

export interface LiveRealRequest {
  aoi: string
  start: string
  end: string
  max_pairs: number
}

export interface LiveJob {
  id: string
  /** 'pull': dates downloaded; 'realclouds': one window searched for real cloudy dates (absent before 2026-12-21). */
  kind?: 'pull' | 'realclouds'
  /** realclouds: the cloudy dates exported, each with a clear reference (open them in the Explorer's real mode). */
  result?: { pairs: string[] } | null
  aoi: string
  bbox: BBox
  dates: string[]
  size_km: [number, number] | null
  area_km2: number | null
  state: 'queued' | 'running' | 'done' | 'failed'
  done: number
  total: number
  ok: string[]
  failed: Record<string, string>
  log: string[]
  error: string | null
  started: string
  finished: string | null
  seconds: number | null
}

export interface CkptOption {
  path: string
  status: string
  name: string
  /** Plain name and group for the picker (from the run log); absent from an older API. */
  label?: string
  group?: string
}

export interface CkptGroup {
  default: string | null
  options: CkptOption[]
  env_var: string
  /** Why this is the default: the preference order, program M's kept v2, or an env var on this machine. */
  default_source?: 'discovered' | 'program_m' | 'env' | null
}

export interface Meta {
  classes: { name: string; color: string }[]
  methods: { id: MethodId; label: string }[]
  layers: { id: LayerId; label: string }[]
  change_types: { type: string; label: string; color: string }[]
  counts: Counts
  checkpoints: { fusion: CkptGroup; classifier: CkptGroup }
  cloud: { min: number; max: number; default: number; step: number }
  seed_max: number
  threads: number
  live?: LiveLimits
  disclaimer: string
}

export interface MethodScores {
  psnr_hidden: number | null
  rmse_hidden: number | null
  miou_hidden: number | null
  agree_hidden: number | null
  miou_whole: number | null
  iou_hidden: (number | null)[] | null
  fractions_hidden: Record<string, number> | null
}

export interface MethodResult {
  method: MethodId
  label: string
  status: 'ok' | 'unavailable' | 'error'
  message: string
  classifier: 'trained' | 'rule' | null
  ckpt: string | null
  seconds: number | null
  images: { filled?: string; landcover?: string; agreement?: string }
  scores: MethodScores
}

export interface CompareRequest {
  aoi: string
  date: string
  cloud: number
  seed: number
  methods: MethodId[]
  fusion_ckpt?: string
  classifier_ckpt?: string
}

export interface CompareResult {
  key: string
  /** 'real': a real cloud + shadow mask from /api/web/realcompare; absent for a synthetic mask. */
  mode?: 'real'
  /** GeoTIFFs in the ZIP download (fills, land-cover maps, hidden mask); absent for results cached before 2026-12-21. */
  geotiffs?: string[]
  settings: {
    aoi: string
    date: string
    split: Split
    /** Synthetic comparisons only. */
    cloud?: number
    seed?: number
    mode?: 'real'
    /** Real comparisons: the clear acquisition the fill is scored against. */
    t_ref?: string | null
    methods: MethodId[]
    fusion_ckpt: string | null
    classifier_ckpt: string | null
  }
  scene: {
    height: number
    width: number
    bounds: Bounds | null
    hidden_fraction: number
    valid_fraction: number
    has_labels: boolean
  }
  reference: { true_optical: string; input_cloudy: string; cloud_mask: string; labels?: string }
  methods: MethodResult[]
  label_fractions_hidden: Record<string, number> | null
  /** Real comparisons only. */
  real?: RealInfo
  elapsed: number
  disclaimer: string
  cached: boolean
}

/** One real cloudy acquisition with an exported clear reference (data/real_clouds/, validation sites). */
export interface RealPair {
  t: string
  t_ref: string | null
  /** t_ref - t in days (negative: the clear image is earlier). */
  gap_days: number | null
  /** Share of the scene under cloud or shadow, and its two parts. */
  hide: number | null
  cloud: number | null
  shadow: number | null
  /** A usable Dynamic World export exists for the clear date (not for every pair). */
  labels?: boolean
}

export interface RealInfo {
  t: string
  t_ref: string | null
  gap_days: number | null
  cloud_share_hidden: number
  shadow_share_hidden: number
  /** The margin the export adds around cloud and shadow (~100 m): hidden and scored as well. */
  margin_share_hidden?: number
  /** PSNR between the two dates on the pixels the cloud left visible: how far apart the dates are anyway. */
  visible_floor_psnr: number | null
}

export interface RealCompareRequest {
  aoi: string
  t: string
  methods: MethodId[]
  fusion_ckpt?: string
  classifier_ckpt?: string
}

export type ChangeSource = 'dw' | 'classifier'
export type ChangeType = 'urban_gain' | 'forest_loss' | 'water_change'

export interface Prf {
  precision: number | null
  recall: number | null
  f1: number | null
  area_ratio: number | null
  counts: number[]
  dw_fraction: number | null
}

export interface ChangeResult {
  key: string
  settings: { aoi: string; split: Split; d1: string; d2: string; source: ChangeSource; classifier_ckpt: string | null }
  maps: string
  n_pixels: number
  classes: string[]
  fractions: { t1: (number | null)[]; t2: (number | null)[] }
  transitions: number[][]
  changed_fraction: number
  by_type: Record<ChangeType, number>
  top_changes: { from: string; to: string; fraction: number }[]
  /** From the source GeoTIFF's grid (null for a geographic CRS); absent for results cached before 2026-12-21. */
  pixel_area_m2?: number | null
  area_km2?: number | null
  /** GeoTIFFs in the ZIP download (both class maps, change type, transition). */
  geotiffs?: string[]
  agreement: Record<ChangeType, Prf> | null
  images: { t1: string; t2: string; change: string }
  change_legend: { type: string; label: string; color: string }[]
  elapsed: number
  disclaimer: string
  cached: boolean
}

// ---------------------------------------------------------------- the August 2-date baseline (blend and difference)
export interface BaselineResult {
  key: string
  version: number
  settings: { aoi: string; split: Split; d1: string; d2: string }
  stats: {
    valid_pixels: number
    changed_pixels: number
    changed_fraction: number | null
    changed_area_km2: number
    regions: number | null
    largest_region_pixels: number | null
    threshold: number | null
    threshold_method: string | null
  }
  direction: { label: string | null; note: string | null }
  images: { fused_1: string; fused_2: string; change: string }
  change_color: string
  elapsed: number
  disclaimer: string
  cached: boolean
}

// ---------------------------------------------------------------- the August 7-stage ablation (on a cached screening)
export interface AblationStage {
  stage: number
  id: string
  name: string
  what: string
  dates: number
  changed_pixels: number | null
  changed_fraction: number | null
  changed_area_km2: number | null
  valid_pixels: number | null
  seconds: number | null
  extra: { label: string; value: number | string | null; kind?: 'pct' }[]
}

export interface AblationResult {
  key: string
  version: number
  settings: { aoi: string; split: Split; dates: string[] }
  pair: [string, string]
  provenance_key: string
  baseline_key: string
  stages: AblationStage[]
  elapsed: number
  disclaimer: string
  cached: boolean
}

// ---------------------------------------------------------------- provenance (rule-based screening, not evaluated)
export type ProvMapId = 'transition' | 'persistence' | 'evidence' | 'confidence' | 'priority'
export type ProvFrameImage = 'optical' | 'sar' | 'fused' | 'w_sar' | 'landcover'

/** A cached run that opens at once (GET /provenance/runs, newest first). */
export interface SavedProvRun {
  aoi: string
  split: Split
  dates: string[]
  created: string | null
}

export interface LegendEntry {
  id: string
  label: string
  color: string
}

export interface ProvFrame {
  index: number
  date: string
  images: Record<ProvFrameImage, string>
  w_sar_mean: number | null
  w_opt_mean: number | null
  class_fractions: number[]
}

export interface Hotspot {
  rank: number
  hotspot_id: string
  centroid_rc: [number, number]
  /** min row, min col, max row, max col (inclusive), in pixels of the site grid. */
  bounding_box: [number, number, number, number]
  area_pixels: number
  area_hectares: number
  area_km2: number
  previous_class: string
  current_class: string
  transition: string
  transition_category: string
  first_detected: string
  last_confirmed: string
  observations: number
  persistence_score: number
  persistence_level: string
  change_magnitude: number
  sar_evidence: number
  optical_evidence: number
  sensor_agreement: number
  sensor_attribution: string
  confidence: number
  confidence_level: string
  priority_score: number
  priority_level: string
  trajectory: string[]
  first_detected_interpolated: boolean
}

export interface ProvenanceResult {
  key: string
  version: number
  created: string
  settings: { aoi: string; split: Split; dates: string[] }
  shape: [number, number]
  pixel_size_m: number
  classes: string[]
  frames: ProvFrame[]
  maps: Record<ProvMapId, string>
  map_shares: Record<ProvMapId, { id: string; pixels: number; fraction: number }[]>
  changed_fraction: number
  moved_fraction: number
  legends: Record<ProvMapId, LegendEntry[]>
  metrics: {
    total_observations?: number
    real_observation_dates?: string[]
    interpolated_observation_dates?: string[]
    total_area_hectares?: number
    changed_area_hectares?: number
    change_percentage?: number
    total_hotspots?: number
  }
  transition_groups: Record<string, { pixels: number; fraction: number }>
  confidence_breakdown: Record<string, number>
  priority_summary: Record<string, number>
  hotspots: Hotspot[]
  hotspots_total: number
  engine: { classifier: string; fusion: string; evaluated: false }
  elapsed: number
  disclaimer: string
  cached: boolean
}

export interface FillMetrics {
  psnr?: number | null
  ssim?: number | null
  /** SSIM of the composite (filled pixels pasted into the true image), as the bootstrap scores it. */
  ssim_composite?: number | null
  rmse?: number | null
  sam_deg?: number | null
}

export interface Gain {
  mean: number | null
  ci95: [number, number] | null
  aoi_ci95: [number, number] | null
  p_scene: number | null
  p_aoi: number | null
  n_scenes: number | null
  n_aois: number | null
  scenes_with_gain: number | null
}

export interface FusionEvalLevel {
  overall: Record<string, FillMetrics>
  gain: Record<string, Gain>
  downstream: Record<string, number | null>
  downstream_iou: Record<string, (number | null)[] | null>
  downstream_gain: { mean: number | null; ci95: [number, number] | null; p_le_0: number | null } | null
  by_class: Record<string, Record<string, number | null>>
  by_aoi: Record<string, Record<string, number | null>>
}

export interface FusionEval {
  file: string
  run: string
  ckpt: string | null
  split: string | null
  n_scenes: number | null
  config: Record<string, unknown>
  levels: Record<string, FusionEvalLevel>
  /** Set on a Stage E rescore (run 'E_<name>'): the original eval file it replaces in this payload. */
  supersedes?: string | null
}

export interface BenchRow {
  key: string
  pipeline: string
  classifier: string
  hidden: number | null
  hidden_std: number | null
  hidden_ci95: [number, number] | null
  whole: number | null
  n: number | null
  iou: (number | null)[] | null
}

export interface Contrast {
  name: string
  diff: number | null
  ci95: [number, number] | null
  aoi_ci95: [number, number] | null
  p: number | null // two-sided bootstrap p
  p_le_0: number | null // one-sided P(difference <= 0)
  p_adj: number | null
  verdict: string | null
}

export interface Benchmark {
  file: string
  name: string
  kind: 'landcover' | 'classifier'
  split: string | null
  fusion: (string | null)[]
  classifiers: (string | null)[]
  n_scenes: number | null
  levels: Record<string, { rows: BenchRow[]; contrasts: Contrast[]; ref: string | null }>
}

export interface TrainingRun {
  file: string
  name: string
  config: Record<string, unknown>
  protocol: string
  params: number | null
  seconds: number | null
  best_iter: number | null
  final: boolean | null
  metrics_on: 'select' | 'val'
  metrics: Record<string, FillMetrics>
}

export interface Story {
  aoi: string
  class: string | null
  expected_sign: number | null
  held_out: boolean | null
  first: string | null
  last: string | null
  clf_delta: number | null
  dw_delta: number | null
  pass: boolean | null
  dates: { date: string; clf: Record<string, number> | null; dw: Record<string, number> | null }[]
}

/** What the study is about: its models by run name, the sizes of its split and its classifiers in plain words. It comes
 *  from the code and the split file, so the pages say the same on a computer without the weights or the scenes. */
export interface Study {
  fusion: string
  classifier: string
  classifiers: Record<string, string>
  train: number
  val: number
  test: number
}

export interface ResultsPayload {
  study?: Study | null
  fusion_eval: FusionEval[]
  landcover: Benchmark[]
  classifier_benchmark: Benchmark[]
  training_runs: TrainingRun[]
  stories: { file: string; name: string; ckpt: string | null; stories: Story[] }[]
  stage_a: { runs: TrainingRun[]; deciders: Record<string, unknown> } | null
  errors: { file: string; error: string }[]
  missing: string[]
  /** Original fusion evals left out because a Stage E rescore of the same checkpoint replaces them. */
  superseded?: { file: string; by: string }[]
  /** How far the final fill's gain carries beyond the validation masks (backend/web/robustness.py). */
  robustness?: Robustness | null
  /** Program M, the post-hoc search for a better fill recipe (backend/web/program_m.py); null before it decided. */
  program_m?: ProgramM | null
  levels: string[]
  disclaimer: string
}

export type Verdict = 'real' | 'suggestive' | 'noise' | 'insufficient' | string

/** One training run's difference from the study's fill, copied from a stats file. */
export interface MCell {
  seed: number
  value: number | null
  ci: [number | null, number | null] | null
  verdict: string | null
  source: string
  /** A seed added after the decision (descriptive only). */
  after?: boolean
}

export interface MCandidate {
  id: string
  /** the way of training in plain words, and its settings */
  recipe: string
  detail?: string
  flags: string | null
  qualifies: boolean
  reasons: string[]
  winner: boolean
  val: MCell[]
  real: MCell[]
  radar: MCell[]
  /** Land cover on the fill: classifier mIoU, candidate − Stage A (agreement with Dynamic World). */
  landcover?: MCell[]
}

export interface ProgramM {
  candidates: MCandidate[]
  winner: string | null
  rule?: string | null
  loro: {
    seeds: (MCell & {
      gain_vs_gaussian: number | null
      n_scenes: number | null
      n_baseline_seeds?: number | null
      /** Descriptive, from loro_vs.py by_region / drop_one (files written from 27 Dec on). */
      n_regions?: number
      regions_ahead?: number
      without_top?: { region: string; value: number } | null
    })[]
    /** Seeds trained after the decision (marked `after`): shown, never part of `mean` or the rule. */
    later?: NonNullable<ProgramM['loro']>['seeds']
    mean: number | null
    status: 'pending' | 'interim' | 'decided'
    mid: number
    kept: boolean | null
    rule: string
  } | null
  source: string
  errors: { file: string; error: string }[]
  missing: string[]
  note?: string
}

/** One saved stats claim, copied as written (mean difference, cluster 95% CI, verdict). */
export interface SavedClaim {
  value: number | null
  ci: [number | null, number | null] | null
  verdict: Verdict | null
  n_scenes: number | null
  n_clusters: number | null
  source?: string
}

export type RobustGroup = 'val' | 'real' | 'loro' | 'sar_missing'

export interface RobustRow extends SavedClaim {
  group: RobustGroup
  seed: number
  /** What the CI is clustered on: sites, or the 6 regions for LORO; null for a point value. */
  cluster: 'aoi' | 'region' | null
  source: string
  /** Radar missing only: the fill's drop from its own radar-on score, with CI and verdict. */
  drop?: SavedClaim
}

export interface FrameGain {
  seed: number
  as_scored: Pick<SavedClaim, 'value' | 'ci' | 'verdict'>
  no_data: Pick<SavedClaim, 'value' | 'ci' | 'verdict'>
  source: string
}

export interface Robustness {
  rows: RobustRow[]
  /** The study's fill against the Gaussian fill on land cover (mIoU, validation, 25% cloud), one per training run,
   *  with the interval over sites. Missing from an older server. */
  landcover?: (SavedClaim & { seed: number; source: string })[]
  /** Per cloud level, the gain of the study's training runs as scored and with the empty border of the exported scenes
   *  marked as missing data (docs/experiments.md, section N). Missing from an older server. */
  frame?: Record<string, FrameGain[]>
  groups: Record<RobustGroup, string>
  lolo: {
    source: string
    seed_counts: { full?: number; loro?: number; lolo?: number } | null
    n_scenes: number | null
    loro_minus_lolo: SavedClaim | null
    full_minus_lolo: SavedClaim | null
    full_minus_loro: SavedClaim | null
  } | null
  errors: { file: string; error: string }[]
  missing: string[]
  metric: string
  note: string
}

export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

/** A request that got no answer at all: the browser's own words for it ("Failed to fetch") help nobody. */
function unreachable(e: unknown): never {
  if (e instanceof TypeError) throw new ApiError('No answer from the app’s server.', 0)
  throw e // a cancelled request
}

async function handle<T>(r: Response): Promise<T> {
  let body: unknown = null
  try {
    body = await r.json()
  } catch {
    body = null
  }
  if (!r.ok) {
    const msg = (body as { error?: string } | null)?.error ?? `${r.status} ${r.statusText || 'request failed'}`
    throw new ApiError(msg, r.status)
  }
  return body as T
}

export function getJSON<T>(url: string, signal?: AbortSignal): Promise<T> {
  return fetch(url, { signal, headers: { Accept: 'application/json' } }).then((r) => handle<T>(r), unreachable)
}

export function postJSON<T>(url: string, payload: unknown, signal?: AbortSignal): Promise<T> {
  return fetch(url, {
    method: 'POST',
    signal,
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(payload),
  }).then((r) => handle<T>(r), unreachable)
}

export const api = {
  meta: (s?: AbortSignal) => getJSON<Meta>('/api/web/meta', s),
  aois: (s?: AbortSignal) => getJSON<{ aois: Aoi[]; counts: Counts }>('/api/web/aois', s),
  results: (s?: AbortSignal) => getJSON<ResultsPayload>('/api/web/results', s),
  compare: (req: CompareRequest, s?: AbortSignal) => postJSON<CompareResult>('/api/web/compare', req, s),
  realclouds: (s?: AbortSignal) =>
    getJSON<{ pairs: Record<string, RealPair[]>; disclaimer: string }>('/api/web/realclouds', s),
  realcompare: (req: RealCompareRequest, s?: AbortSignal) =>
    postJSON<CompareResult>('/api/web/realcompare', req, s),
  change: (q: { aoi: string; d1: string; d2: string; source: ChangeSource }, s?: AbortSignal) =>
    getJSON<ChangeResult>(`/api/web/change?${new URLSearchParams(q).toString()}`, s),
  baseline: (q: { aoi: string; d1: string; d2: string }, s?: AbortSignal) =>
    getJSON<BaselineResult>(`/api/web/baseline?${new URLSearchParams(q).toString()}`, s),
  /** 404 until the screening has run for these dates (it never starts the slow engine itself). */
  ablation: (q: { aoi: string; dates: string[] }, s?: AbortSignal) =>
    getJSON<AblationResult>(`/api/web/ablation?${new URLSearchParams({ aoi: q.aoi, dates: q.dates.join(',') }).toString()}`, s),
  /** peek: the cached run, or a 404 ApiError when these dates were never run (never starts the engine). */
  provenance: (q: { aoi: string; dates?: string[]; peek?: boolean }, s?: AbortSignal) => {
    const p = new URLSearchParams({ aoi: q.aoi })
    if (q.dates?.length) p.set('dates', q.dates.join(','))
    if (q.peek) p.set('peek', '1')
    return getJSON<ProvenanceResult>(`/api/web/provenance?${p.toString()}`, s)
  },
  provenanceRuns: (s?: AbortSignal) => getJSON<{ runs: SavedProvRun[] }>('/api/web/provenance/runs', s),
  health: (s?: AbortSignal) => getJSON<{ status: string }>('/api/health', s),
  /** Start a live pull from Earth Engine (202 with the job; 409 while another pull runs). */
  liveStart: (req: LiveRequest, s?: AbortSignal) => postJSON<LiveJob>('/api/web/live', req, s),
  liveJob: (id: string, s?: AbortSignal) => getJSON<LiveJob>(`/api/web/live/jobs/${encodeURIComponent(id)}`, s),
  liveJobs: (s?: AbortSignal) => getJSON<{ jobs: LiveJob[] }>('/api/web/live/jobs', s),
  /** Search a pulled live area for real cloudy dates (202 with the job; 409 while another Earth Engine job runs). */
  liveRealClouds: (req: LiveRealRequest, s?: AbortSignal) => postJSON<LiveJob>('/api/web/live/realclouds', req, s),
}

export type RealLayerId = 'cloudy' | 'clear' | 'radar' | 'mask' | 'labels'

export function realLayerUrl(aoi: string, t: string, layer: RealLayerId): string {
  return `/api/web/realclouds/${encodeURIComponent(aoi)}/${encodeURIComponent(t)}/${layer}.png`
}

export function layerUrl(aoi: string, date: string, layer: LayerId): string {
  return `/api/web/layer/${encodeURIComponent(aoi)}/${encodeURIComponent(date)}/${layer}.png`
}
