import { Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import type { Aoi } from '../lib/api'
import { SPLIT_COLORS } from '../lib/colors'
import { prettyAoi } from '../lib/format'
import { useTheme } from '../lib/theme'

/** Searchable site list, validation sites first (the ones the numbers are about), then training sites. */
export function AoiPicker({ aois, value, onChange, withheld }: { aois: Aoi[]; value?: string; onChange: (aoi: string) => void; withheld?: number }) {
  const theme = useTheme()
  const [q, setQ] = useState('')
  const groups = useMemo(() => {
    const ql = q.trim().toLowerCase()
    const hit = (a: Aoi) => !ql || a.aoi.toLowerCase().includes(ql) || prettyAoi(a.aoi).toLowerCase().includes(ql)
    return (['val', 'train', 'unassigned'] as const)
      .map((s) => ({ split: s, items: aois.filter((a) => a.split === s && hit(a)) }))
      .filter((g) => g.items.length)
  }, [aois, q])
  return (
    <aside className="sidebar glass" aria-label="Sites">
      <div className="row gap-8" style={{ position: 'relative' }}>
        <Search size={15} style={{ position: 'absolute', left: 12, color: 'var(--text-3)' }} aria-hidden />
        <input
          className="search grow"
          type="search"
          placeholder="Search sites"
          aria-label="Search sites"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          style={{ paddingLeft: 34 }}
        />
      </div>
      <div className="aoi-list" role="listbox" aria-label="Sites">
        {groups.map((g) => (
          <div key={g.split}>
            <div className="aoi-group eyebrow">
              {g.split === 'val' ? 'Validation' : g.split === 'train' ? 'Training' : 'Other'} · {g.items.length}
            </div>
            {g.items.map((a) => (
              <button
                key={a.aoi}
                type="button"
                role="option"
                aria-selected={a.aoi === value}
                aria-current={a.aoi === value}
                className="aoi-item"
                onClick={() => onChange(a.aoi)}
              >
                <span className="swatch round" style={{ background: SPLIT_COLORS[theme][a.split], boxShadow: '0 0 0 2px var(--chart-surface)' }} />
                <span className="grow stack">
                  <span className="name">{prettyAoi(a.aoi)}</span>
                  <span className="faint num xs">{a.dates.length} dates · {a.dates[0]?.slice(0, 4)}–{a.dates[a.dates.length - 1]?.slice(0, 4)}</span>
                </span>
              </button>
            ))}
          </div>
        ))}
        {!groups.length && <div className="small faint" style={{ padding: 10 }}>No site matches.</div>}
      </div>
      {withheld ? (
        <div className="xs faint" style={{ padding: '4px 4px 0' }}>
          {withheld} test-split sites are withheld until the Phase 5 sign-off.
        </div>
      ) : null}
    </aside>
  )
}
