import { AnimatePresence, motion } from 'framer-motion'
import type { Aoi } from '../lib/api'
import { bboxKm, fmtLat, fmtLon, prettyAoi } from '../lib/format'
import { SplitBadge, softSpring } from './ui'

const TICKS = Array.from({ length: 72 }, (_, i) => i * 5)

/** Glassy "lens" with orbit rings: the selected site's coordinates as the telemetry readout. */
export function OrbitLens({ aoi }: { aoi?: Aoi }) {
  const km = bboxKm(aoi?.bounds)
  return (
    <div className="lens" aria-live="polite">
      <div className="ring r1" />
      <svg className="ticks" viewBox="-100 -100 200 200" aria-hidden>
        {TICKS.map((d) => (
          <line
            key={d}
            x1={0}
            y1={-100}
            x2={0}
            y2={d % 30 === 0 ? -93 : -97}
            transform={`rotate(${d})`}
            stroke="currentColor"
            strokeOpacity={d % 30 === 0 ? 0.45 : 0.2}
            strokeWidth={d % 30 === 0 ? 1 : 0.6}
          />
        ))}
      </svg>
      <div className="ring r2" />
      <div className="sat" aria-hidden />
      <div className="ring r3" />
      <AnimatePresence mode="wait">
        <motion.div
          key={aoi?.aoi ?? 'none'}
          className="readout"
          initial={{ opacity: 0, scale: 0.96, filter: 'blur(4px)' }}
          animate={{ opacity: 1, scale: 1, filter: 'blur(0px)' }}
          exit={{ opacity: 0, scale: 0.98, filter: 'blur(4px)' }}
          transition={softSpring}
        >
          {aoi ? (
            <>
              <span className="eyebrow">Selected site</span>
              <div className="coord">
                {fmtLat(aoi.center?.[0])}
                <br />
                {fmtLon(aoi.center?.[1])}
              </div>
              <div className="small" style={{ maxWidth: 150, fontWeight: 560 }}>
                {prettyAoi(aoi.aoi)}
              </div>
              <div className="row gap-8">
                <SplitBadge split={aoi.split} />
                <span className="badge">{aoi.dates.length} dates</span>
              </div>
              {km && (
                <span className="num xs faint">
                  {km[0].toFixed(1)} × {km[1].toFixed(1)} km
                </span>
              )}
            </>
          ) : (
            <>
              <span className="eyebrow">No site selected</span>
              <div className="small muted" style={{ maxWidth: 150 }}>
                Pick a glowing point on the globe or a site below.
              </div>
            </>
          )}
        </motion.div>
      </AnimatePresence>
    </div>
  )
}
