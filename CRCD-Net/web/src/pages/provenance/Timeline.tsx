// The dates of a run as a strip of small prints under the large one: pick a date to see it large, pick the kind of
// picture for all of them, or play them in order.
import { Pause, Play } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Thumbs } from '../../components/Print'
import { Segmented } from '../../components/ui'
import type { ProvFrameImage } from '../../lib/api'
import { fmtDate } from '../../lib/format'

export const KINDS: { id: ProvFrameImage; label: string; what: string }[] = [
  { id: 'optical', label: 'True colour', what: 'Sentinel‑2. After a run every date has the same stretch, so they can be compared.' },
  { id: 'sar', label: 'Radar', what: 'Sentinel‑1, VV and VH in false colour. It sees through cloud.' },
  { id: 'landcover', label: 'Land cover', what: 'From hand‑set rules on NDVI and radar, not from the trained classifier.' },
  { id: 'fused', label: 'Blend', what: 'Radar and optical as the rules read them. It is not a cloud fill.' },
  { id: 'w_sar', label: 'Radar weight', what: 'Bright where the rules lean on radar, dark where they trust the optical image.' },
]

export interface Frame {
  date: string
  images: Partial<Record<ProvFrameImage, string>>
}

export function Timeline({
  frames,
  kind,
  setKind,
  at,
  setAt,
}: {
  frames: Frame[]
  kind: ProvFrameImage
  setKind: (k: ProvFrameImage) => void
  /** the date on show, or null while a map of the whole period is */
  at: number | null
  setAt: (next: (was: number | null) => number) => void
}) {
  const n = frames.length
  const [playing, setPlaying] = useState(false)
  useEffect(() => {
    if (!playing) return
    const id = setInterval(() => setAt((x) => (x === null ? 0 : (x + 1) % n)), 1400)
    return () => clearInterval(id)
  }, [playing, n, setAt])
  // a map picked on the side ends the sequence
  useEffect(() => {
    if (at === null) setPlaying(false)
  }, [at])
  const kinds = KINDS.filter((k) => frames.some((f) => f.images[k.id]))
  return (
    <div className="dates">
      <div className="dates-bar">
        <button
          type="button"
          className="btn small"
          onClick={() => {
            if (!playing) setAt((x) => (x === null || x === n - 1 ? 0 : x + 1))
            setPlaying(!playing)
          }}
        >
          {playing ? <Pause size={15} strokeWidth={2.4} aria-hidden /> : <Play size={15} strokeWidth={2.4} aria-hidden />}
          {playing ? 'Pause' : 'Play the dates'}
        </button>
        <Segmented size="small" label="Kind of picture" value={kind} onChange={setKind} options={kinds.map((k) => ({ value: k.id, label: k.label }))} />
      </div>
      <Thumbs
        label="Date on show"
        items={frames.map((f, i) => ({ id: String(i), label: fmtDate(f.date), src: f.images[kind] ?? null, pixels: kind === 'landcover' }))}
        value={at === null ? '' : String(at)}
        onChange={(id) => {
          setPlaying(false)
          setAt(() => Number(id))
        }}
      />
    </div>
  )
}
