// Typed client for the Flask web API (backend/api/web_routes.py). Same origin: /api is proxied by Vite in dev and
// served by Flask next to the built app in production.

export type Split = 'train' | 'val' | 'unassigned' | 'live'
export type MethodId = 'multidate' | 'baseline' | 'fusion' | 'cloud_aware' | 'updated'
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
  /** The newest cloudy image of a pulled area: how many days back it looks, the share under cloud it accepts, and how many
   *  days to either side the images lie that come with it. */
  newest?: { days: number; cover: [number, number]; near_days?: number }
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
  /** 'pull': dates downloaded; 'realclouds': one window searched for real cloudy dates (absent before 2026-12-21);
   *  'newest': the newest image with a cloud worth filling. */
  kind?: 'pull' | 'realclouds' | 'newest'
  /** The searches: the cloudy dates exported (they open in the Explorer's real mode); newest: the images of the same days
   *  that came with it, and the newer images left out. */
  result?: { pairs: string[]; near?: NearImage[]; passed_over?: { t: string; why: string }[] } | null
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
  /** Why this is the default: the preference order, program M's kept v2, the classifier that agrees best after the
   *  multi-date fill (section T), or an env var on this machine. */
  default_source?: 'discovered' | 'program_m' | 'section_t' | 'env' | null
}

export interface Meta {
  classes: { name: string; color: string }[]
  methods: { id: MethodId; label: string }[]
  layers: { id: LayerId; label: string }[]
  change_types: { type: string; label: string; color: string }[]
  /** The steps of the doubt pictures: how likely the class put down is wrong. */
  doubt?: { label: string; color: string }[]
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
  classifier: 'trained' | 'rule' | 'old maps' | null
  ckpt: string | null
  seconds: number | null
  images: { filled?: string; landcover?: string; agreement?: string; doubt?: string }
  scores: MethodScores
  /** The part of the hidden ground the land-cover map is sure of (likelihood of `from` or more that Dynamic World agrees),
   *  and how often Dynamic World did agree there and on the rest. Absent where it was not measured or did not hold up. */
  sure?: { from: number; share: number; agrees: number | null; rest_agrees: number | null } | null
  /** Multi-date fill and updated map: the other dates they were built from, nearest first. */
  refs?: string[] | null
  /** Multi-date fill only: the images of the same days it was given, the clearest first. */
  near?: string[] | null
  /** Multi-date fill only: the share of the hidden pixels that at least one of them shows. */
  covered?: number | null
  /** Multi-date fill only: the PSNR it expects, told from the visible ground alone, and how far off nine in ten are. */
  expected?: { psnr: number; margin: number } | null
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
    /** Real comparisons: the clear acquisition the fill is scored against; null when none was taken near the cloudy date. */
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
  /** true_optical is absent for a real cloud without a clear image near it. */
  reference: { true_optical?: string; input_cloudy: string; cloud_mask: string; labels?: string }
  methods: MethodResult[]
  label_fractions_hidden: Record<string, number> | null
  /** Real comparisons only. */
  real?: RealInfo
  elapsed: number
  disclaimer: string
  cached: boolean
}

/** An image taken a few days from a cloudy one, and the share of it under cloud or shadow. */
export interface NearImage {
  t: string
  hide: number
}

/** One real cloudy acquisition, with an exported clear reference (the study's 24 always have one). */
export interface RealPair {
  t: string
  /** null: a live area's newest image. Every image of its days goes into the fill, so there is none to score it against. */
  t_ref: string | null
  /** Those images, the clearest first; empty for a scene with a reference. */
  near?: NearImage[]
  /** The days its radar image was taken. */
  radar?: string[]
  /** t_ref - t in days (negative: the clear image is earlier). */
  gap_days: number | null
  /** Share of the scene that is hidden, and what of it is cloud and shadow; the rest is the margin around them. */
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
  /** The images of the same days, with the share of the hidden ground each shows, and what they show together. */
  near?: (NearImage & { shows: number })[]
  near_shown?: number | null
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
  /** share of the ground; a forest that became urban counts twice, `other` is what is none of the three */
  by_type: Record<ChangeType | 'other', number>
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

// ---------------------------------------------------------------- provenance: where a site changed over its dates
/** From which likelihood on a pixel is shown: 15%, 30% or 50%. */
export type ProvBarId = 'more' | 'balanced' | 'surer'
export type ProvMapId = 'likelihood' | 'kind' | 'since'
export type ProvFrameImage = 'optical' | 'sar' | 'landcover'

export interface LegendEntry {
  id: string
  label: string
  color: string
}

export interface ProvFrame {
  index: number
  date: string
  images: Record<ProvFrameImage, string>
  class_fractions: number[]
}

export interface Hotspot {
  rank: number
  /** min row, min col, max row, max col (inclusive), in pixels of the site grid. */
  bounding_box: [number, number, number, number]
  centre: [number, number]
  /** longitude, latitude of the centre; null without a georeferenced file */
  lonlat: [number, number] | null
  area_pixels: number
  area_hectares: number
  /** mean over its pixels, 0 to 1 */
  likelihood: number
  /** the sum over its pixels: how much of it probably changed */
  expected_hectares: number
  /** an id of `legends.kind` */
  kind: string
  previous_class: string
  current_class: string
  /** of its pixels that switched class, the share with exactly this change */
  same_kind: number
  first_seen: string
  last_before: string
  /** how far the image moved here, in units of what is usual for the scene */
  optical: number
  radar: number
  /** Dynamic World's word on it: of its pixels the share it is sure of on both dates, and of those the share that changed
   *  there too; null without its labels */
  dw: { sure: number; changed: number | null } | null
  /** per date the class with the highest mean probability over the hotspot */
  trajectory: { class: string; probability: number }[]
}

export interface ProvBar {
  from: number
  maps: Record<ProvMapId, string>
  map_shares: Record<ProvMapId, { id: string; pixels: number; fraction: number }[]>
  shown_fraction: number
  shown_hectares: number
  /** ground left out as a swap between farmland and forest that would be shown if those counted; null where they do */
  aside_fraction: number | null
  /** on this site: of the pixels shown the share that changed for Dynamic World too, of all that changed there the share
   *  shown, and the same without swaps between farmland and forest; null without its labels, or with too few pixels to tell */
  agreement: { right: number | null; found: number | null; found_rest: number | null } | null
  hotspots: Hotspot[]
  hotspots_total: number
}

export interface ProvenanceResult {
  key: string
  version: number
  created: string
  settings: { aoi: string; split: Split; dates: string[]; /** false: without those between farmland and forest */ swaps: boolean; classifier_ckpt: string | null }
  shape: [number, number]
  pixel_size_m: number
  classes: string[]
  frames: ProvFrame[]
  bars: Record<ProvBarId, ProvBar>
  legends: Record<ProvMapId, LegendEntry[]>
  files: { geotiff: boolean; geojson: boolean }
  classifier: string
  /** a second recipe read together with it, each counting half */
  second?: string | null
  /** how many networks were averaged */
  runs: number
  elapsed: number
  note: string
  cached: boolean
}

/** How often a way of flagging change is right, against Dynamic World on the validation sites. */
export interface ProvScore {
  share_of_site: number | null
  /** of the flagged pixels, the share that changed for Dynamic World too */
  right: number | null
  /** of all pixels that changed for Dynamic World, the share that is flagged */
  found: number | null
  f1: number | null
  hotspots: number | null
  held: number | null
  judged: number | null
  same_date: number | null
  class_right: number | null
}

export type ProvElsewhere = Pick<ProvScore, 'right' | 'found' | 'held'>

/** What was measured for one way of reading: with or without the swaps between farmland and forest. */
export interface ProvRecord {
  bars: Record<ProvBarId, ProvScore & { from: number; color: string }>
  /** site by site: the share that changed for Dynamic World, then what each setting (and the rules) made of it */
  places: ({ aoi: string; changed: number } & Record<ProvBarId | 'rules', { right: number | null; found: number | null }>)[]
  said_and_true: { from: number; pixels: number; changed: number | null }[]
  /** of what changed for Dynamic World, the share that only swapped between farmland and forest; and at each setting the
   *  share shown of all the rest, a mean of `sites`, and of those swaps */
  beyond_swaps: { swaps: number | null; sites: number; found: Record<ProvBarId, number | null>; found_swaps: Record<ProvBarId, number | null> } | null
  /** the same sites read with only their first and last date */
  two_dates: Pick<ProvRecord, 'bars' | 'places' | 'said_and_true' | 'beyond_swaps'> | null
  /** the training sites, each read by a network that never saw its region */
  new_region: { sites: number; sites_with_change: number; bars: Record<ProvBarId, ProvElsewhere>; rules: ProvElsewhere } | null
}

type KindShare = { share: number | null; /** with enough such pixels to tell */ sites: number }

/** By kind of change, at the training sites read by networks that never saw their region. */
export interface ProvKinds {
  sites: number
  /** labelled pixels of a kind a site needs */
  least: number
  rows: { id: string; label: string; bars: Record<ProvBarId, { right: KindShare; found: KindShare }> }[]
}

/** GET /ablation: the measured numbers behind the Provenance page (docs/experiments.md sections V, X.3 and AB). */
export interface ProvMeasured extends ProvRecord {
  classifier: string
  second?: string | null
  runs: number
  sites: number
  sites_with_change: number
  /** the average precision of a guess: the share that changed */
  chance: number
  steps: { id: string; name: string; what: string; ap: number | null; right_at_a_quarter: number | null }[]
  rules: ProvScore
  /** the classifier's maps of the first and the last date, simply compared */
  maps: ProvScore
  /** the reading that leaves out swaps between farmland and forest */
  apart: ProvRecord | null
  kinds: ProvKinds | null
  claims: { id: string; name: string; metric: string; mean_diff: number; verdict: Verdict; aoi_ci: [number, number]; sites_ahead: number; n_sites: number }[]
  note: string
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
  /** The share of a scene its drawn clouds hid on average. The level itself is the least each of them hides. */
  hidden?: number | null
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
  /** The multi-date fill, made after the study (backend/web/multidate.py); null before it was scored. */
  multidate?: Multidate | null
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

/** A mean gain in dB with its 95% interval over sites, and how many sites gain. */
export interface SiteGain {
  value: number | null
  ci: [number | null, number | null] | null
  n: number | null
  n_sites: number
  sites_ahead: number
}

/** One way of filling, scored against the Gaussian fill on the same scenes and clouds. */
export interface MultidateRow {
  id: string
  psnr: number | null
  ssim: number | null
  gain: SiteGain
  over_study: SiteGain | null
  /** gain on hidden pixels whose Dynamic World class differs from the nearest other date, and on the others */
  changed: number | null
  same: number | null
  scenes_ahead: number | null
}

/** One way to a land-cover map under the cloud, scored on the hidden pixels against Dynamic World. */
export interface MapScore {
  miou: number | null
  std: number | null
  agree: number | null
  /** share of the scored pixels whose class differs from the nearest other date, how much of that the map finds, and how
   *  much of what it calls changed is right */
  changed_share: number | null
  found: number | null
  right: number | null
  /** the updated map's lead over this one, with the interval over sites */
  updated_minus: { value: number | null; ci: [number, number] | null } | null
}

/** The multi-date fill's saved scores: post hoc, validation sites only. A part that was not scored is null. */
export interface ExpectScore {
  n: number
  /** mean measured PSNR, and how far below the foretold one it lies on average (negative: above) */
  measured: number | null
  lower: number | null
  /** mean distance between the two, how many scenes lie within `margin`, and the distance when guessing the other sites' mean */
  miss: number | null
  n_within: number
  margin: number | null
  guess: number | null
  /** both values of every scene (only where every other date was used) */
  scenes?: { aoi: string; date: string; expected: number; measured: number }[]
}

/** The multi-date fill with an image of the same days, against the same fill without it. */
export interface NearScore {
  n: number | null
  /** share of the hidden ground that image shows on average; the gain over the whole gap, and there */
  shown: number | null
  gain: SiteGain
  gain_shown: SiteGain
  scenes_ahead: number | null
  /** the same ground when the image is only pasted in */
  copied: SiteGain
  /** mean PSNR over the whole gap, how far off the foretold one is, and on how many scenes it lies within the margin */
  measured: number | null
  miss: number | null
  margin: number | null
  n_within: number | null
}

/** The fills at places drawn by lot, which belong to no split: gains over the Gaussian fill everywhere (`all`), by the main cover
 *  of the place, by part of the world and by season. */
export interface Elsewhere {
  level: string
  places: { name: string; multidate: DrawnGain; study: DrawnGain; v2: DrawnGain }[]
  /** the multi-date fill's gain at the places kept aside while its settings were chosen on the others */
  aside?: DrawnGain | null
  /** scenes with an estimate by the multi-date fill itself, and how many of them lie within `margin` dB of the measured PSNR */
  n: number
  n_within: number
  margin: number | null
  verdicts: Record<string, Verdict>
  /** scenes with another date, and how many have only or none of their own time of year among them */
  seasons?: Record<'validation' | 'drawn', { scenes: number; same: number; none: number }> | null
}

export type DrawnGain = SiteGain & { scenes_ahead: number }

/** A difference, its interval over sites and the verdict of the study's rule. */
export interface DateClaim {
  value: number | null
  ci: [number | null, number | null]
  verdict: Verdict
  n: number
  n_sites: number
  sites_ahead: number
}

/** Real cloudy scenes of the training sites, scored after the validation ones (docs/experiments.md, section AF). Every network and
 *  classifier in it was trained without the region of the site, except in the claim `study`. */
export interface RealMore {
  /** `a` and `b`: the two scores the claim compares; `site_mean`: the mean difference of a site (mIoU is scored on all pixels together) */
  claims: Record<string, DateClaim & { a: number | null; b: number | null; scenes_ahead: number | null; site_mean?: number | null }>
  /** the gain over the Gaussian fill from dates before the cloudy one alone */
  past?: SiteGain | null
  /** the gain over the Gaussian fill where one can see a cloud under the mask, and where there is thin haze or nothing */
  seen: { n: number; gain: number | null } | null
  thin: { n: number; gain: number | null } | null
  /** the fill under the cloud against ground that lay open on both days, dB: what two days differ by anyway */
  over_open_ground?: number | null
  /** by how many dB the PSNR that the fill foretells lies above the measured one */
  foretold_over: number | null
  /** the sites where the Gaussian fill is closer, with the class that covers most of them */
  behind?: { gain: number | null; cover: string | null; share: number | null }[]
  /** the fewest and the most days between a cloudy image and the clear one beside it */
  days?: [number, number] | null
}

export interface Multidate {
  fill: Record<string, { n: number | null; gaussian_psnr: number | null; gaussian_ssim: number | null; rows: MultidateRow[] }> | null
  /** the same scores with the empty borders of the exported scenes marked as missing data */
  fill_no_frame?: Multidate['fill']
  real: {
    rows: (Omit<MultidateRow, 'ssim' | 'changed' | 'same'> & { gaussian_psnr: number | null; study_psnr: number | null })[]
    /** way of filling -> classifier -> mIoU on the hidden pixels, mean over the classifier's training runs */
    miou: Record<string, Record<string, number>>
  } | null
  landcover: Record<string, Record<string, { id: string; miou: number | null; std: number | null; agree: number | null; minus_nofill: { value: number | null; ci: [number, number] | null } | null }[]>> | null
  /** level -> classifier -> way of filling -> kind of change -> scores against Dynamic World's change, first and last date */
  change: Record<string, Record<string, Record<string, Record<string, { precision: number | null; recall: number | null; f1: number | null }>>>> | null
  /** level (or 'real') -> which other dates it may use -> map -> scores: older maps, the classifier's maps, and both together */
  map?: Record<string, Partial<Record<'all' | 'past', { n: number | null; maps: Record<string, MapScore> }>>> | null
  /** cloud on every other date -> the fill's gain at `level` cloud today */
  cloudy?: Record<string, { level: string; gain: SiteGain }> | null
  /** level (or 'real') -> which other dates it may use -> how far the PSNR the fill foretells lies from the measured one */
  expect?: Record<string, Partial<Record<'all' | 'past', ExpectScore>>> | null
  /** level -> what one more image adds, taken a few days from the day itself */
  near?: Record<string, NearScore> | null
  /** level -> that gain, where the added image shows the ground, by the days between the two */
  near_across?: Record<string, { from: number; to: number; gain: SiteGain; scenes_ahead: number | null }[]> | null
  /** level -> the lead of the fill from all images of the same days over the one from the clearest of them alone */
  several?: Record<string, { images: number; places: number; lead: number | null; images_ahead: number }> | null
  elsewhere?: Elsewhere | null
  claims?: Record<string, DateClaim> | null
  real_more?: RealMore | null
  note: string
  errors: { file: string; error: string }[]
  missing: string[]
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
  /** How often the change reading is right, and what each of its steps adds; 404 when nothing was scored. */
  provenanceMeasured: (s?: AbortSignal) => getJSON<ProvMeasured>('/api/web/ablation', s),
  provenance: (q: { aoi: string; dates: string[]; swaps?: boolean }, s?: AbortSignal) =>
    getJSON<ProvenanceResult>(`/api/web/provenance?${new URLSearchParams({ aoi: q.aoi, dates: q.dates.join(','), ...(q.swaps !== undefined && { swaps: q.swaps ? '1' : '0' }) }).toString()}`, s),
  health: (s?: AbortSignal) => getJSON<{ status: string }>('/api/health', s),
  /** Start a live pull from Earth Engine (202 with the job; 409 while another pull runs). */
  liveStart: (req: LiveRequest, s?: AbortSignal) => postJSON<LiveJob>('/api/web/live', req, s),
  liveJob: (id: string, s?: AbortSignal) => getJSON<LiveJob>(`/api/web/live/jobs/${encodeURIComponent(id)}`, s),
  liveJobs: (s?: AbortSignal) => getJSON<{ jobs: LiveJob[] }>('/api/web/live/jobs', s),
  /** Search a pulled live area for real cloudy dates (202 with the job; 409 while another Earth Engine job runs). */
  liveRealClouds: (req: LiveRealRequest, s?: AbortSignal) => postJSON<LiveJob>('/api/web/live/realclouds', req, s),
  /** Fetch the newest cloudy image of a pulled live area (202 with the job; 409 while another one runs). */
  liveNewest: (aoi: string, s?: AbortSignal) => postJSON<LiveJob>('/api/web/live/newest', { aoi }, s),
}

export type RealLayerId = 'cloudy' | 'clear' | 'radar' | 'mask' | 'labels' | `near-${string}`

/** The scene under a drawn cloud, before anything is filled. */
export function cloudyUrl(aoi: string, date: string, cloud: number, seed: number): string {
  return `/api/web/cloudy/${encodeURIComponent(aoi)}/${encodeURIComponent(date)}.png?cloud=${cloud}&seed=${seed}`
}

export function realLayerUrl(aoi: string, t: string, layer: RealLayerId): string {
  return `/api/web/realclouds/${encodeURIComponent(aoi)}/${encodeURIComponent(t)}/${layer}.png`
}

export function layerUrl(aoi: string, date: string, layer: LayerId): string {
  return `/api/web/layer/${encodeURIComponent(aoi)}/${encodeURIComponent(date)}/${layer}.png`
}
